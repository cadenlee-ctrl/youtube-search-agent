"""YouTube 콘텐츠 추출 및 처리 도구"""

import os
import re
from typing import Dict, List, Optional
from pathlib import Path
import tempfile
import subprocess

# YouTube 관련
try:
    import yt_dlp
    HAS_YT_DLP = True
except ImportError:
    HAS_YT_DLP = False
    from pytube import YouTube

from googleapiclient.discovery import build

# Google Cloud Speech-to-Text
from google.cloud import speech_v1p1beta1 as speech

# 오디오 처리 (조건부 import)
try:
    from pydub import AudioSegment
    HAS_PYDUB = True
except ImportError:
    HAS_PYDUB = False
    print("Warning: pydub not available. Audio conversion will use ffmpeg directly.")


class YouTubeContentExtractor:
    """YouTube 영상에서 음성을 추출하고 텍스트로 변환"""
    
    def __init__(self, youtube_api_key: Optional[str] = None):
        """
        Args:
            youtube_api_key: YouTube Data API v3 키
        """
        self.youtube_api_key = youtube_api_key or os.getenv('YOUTUBE_API_KEY') or os.getenv('GOOGLE_API_KEY')
        self.speech_client = speech.SpeechClient()
        
    def extract_video_id(self, url: str) -> str:
        """YouTube URL에서 비디오 ID 추출"""
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?]+)',
            r'youtube\.com\/embed\/([^&\n?]+)',
            r'youtube\.com\/shorts\/([^&\n?]+)',  # 숏츠 지원
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        raise ValueError(f"유효하지 않은 YouTube URL: {url}")
    
    def download_audio(self, video_url: str, output_dir: Optional[str] = None) -> str:
        """
        YouTube 영상의 오디오를 다운로드
        
        Args:
            video_url: YouTube 영상 URL
            output_dir: 저장 디렉토리 (None이면 임시 디렉토리)
            
        Returns:
            다운로드된 오디오 파일 경로
        """
        if output_dir is None:
            output_dir = tempfile.mkdtemp()
        
        if HAS_YT_DLP:
            # yt-dlp 사용 (더 안정적)
            video_id = self.extract_video_id(video_url)
            output_template = os.path.join(output_dir, f'{video_id}.%(ext)s')
            
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': output_template,
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(video_url, download=True)
                # 실제 다운로드된 파일 찾기
                for ext in ['webm', 'm4a', 'mp3', 'opus']:
                    output_path = os.path.join(output_dir, f'{video_id}.{ext}')
                    if os.path.exists(output_path):
                        return output_path
                        
                raise ValueError("다운로드된 오디오 파일을 찾을 수 없습니다")
        else:
            # pytube 폴백
            yt = YouTube(video_url)
            audio_stream = yt.streams.filter(only_audio=True).first()
            
            if not audio_stream:
                raise ValueError("오디오 스트림을 찾을 수 없습니다")
            
            output_path = audio_stream.download(output_path=output_dir)
            return output_path
    
    def convert_to_wav(self, audio_path: str) -> str:
        """
        오디오 파일을 WAV 형식으로 변환 (Speech-to-Text API용)
        
        Args:
            audio_path: 원본 오디오 파일 경로
            
        Returns:
            변환된 WAV 파일 경로
        """
        wav_path = audio_path.rsplit('.', 1)[0] + '.wav'
        
        if HAS_PYDUB:
            # pydub 사용
            audio = AudioSegment.from_file(audio_path)
            # Speech-to-Text에 최적화된 설정: 16kHz, mono, 16-bit PCM
            audio = audio.set_frame_rate(16000).set_channels(1).set_sample_width(2)
            audio.export(wav_path, format='wav')
        else:
            # ffmpeg 직접 사용
            import subprocess
            cmd = [
                'ffmpeg', '-i', audio_path,
                '-ar', '16000',  # 16kHz
                '-ac', '1',      # mono
                '-sample_fmt', 's16',  # 16-bit
                '-y',  # overwrite
                wav_path
            ]
            subprocess.run(cmd, check=True, capture_output=True)
        
        return wav_path
    
    def transcribe_audio(self, audio_path: str, language_code: str = 'ko-KR') -> str:
        """
        Google Cloud Speech-to-Text API로 음성을 텍스트로 변환
        
        Args:
            audio_path: 오디오 파일 경로
            language_code: 언어 코드 (기본값: 한국어)
            
        Returns:
            변환된 텍스트
        """
        import os
        import wave
        
        # 오디오 길이 확인
        with wave.open(audio_path, 'rb') as wav:
            frames = wav.getnframes()
            rate = wav.getframerate()
            duration = frames / float(rate)
        
        print(f"오디오 길이: {duration:.1f}초")
        
        # 60초 이하면 직접 전송
        if duration <= 60:
            with open(audio_path, 'rb') as audio_file:
                content = audio_file.read()
            
            audio = speech.RecognitionAudio(content=content)
            
            config = speech.RecognitionConfig(
                encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                sample_rate_hertz=16000,
                language_code=language_code,
                enable_automatic_punctuation=True,
                model='latest_long',
            )
            
            print("음성 인식 중... (짧은 오디오)")
            response = self.speech_client.recognize(config=config, audio=audio)
            
            # 결과 조합
            transcript = ""
            for result in response.results:
                transcript += result.alternatives[0].transcript + " "
            
            return transcript.strip()
        else:
            # 긴 오디오는 청크로 나눠서 처리
            print("음성 인식 중... (긴 오디오 - 분할 처리)")
            return self._transcribe_long_audio_chunks(audio_path, language_code)
    
    def _transcribe_long_audio_chunks(self, audio_path: str, language_code: str) -> str:
        """
        긴 오디오를 청크로 나눠서 인식
        """
        import subprocess
        import math
        import wave
        
        # 오디오 길이 확인
        with wave.open(audio_path, 'rb') as wav:
            frames = wav.getnframes()
            rate = wav.getframerate()
            duration = frames / float(rate)
        
        # 30초 청크로 분할
        chunk_duration = 30  # 30초
        chunks = math.ceil(duration / chunk_duration)
        
        full_transcript = ""
        
        for i in range(chunks):
            print(f"  청크 {i+1}/{chunks} 처리 중...")
            
            start_time = i * chunk_duration
            
            # ffmpeg로 청크 추출
            import tempfile
            temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            chunk_path = temp_file.name
            temp_file.close()
            
            cmd = [
                'ffmpeg', '-i', audio_path,
                '-ss', str(start_time),
                '-t', str(chunk_duration),
                '-ar', '16000',
                '-ac', '1',
                '-sample_fmt', 's16',
                '-y',
                chunk_path
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            
            try:
                # 청크 인식
                with open(chunk_path, 'rb') as audio_file:
                    content = audio_file.read()
                
                audio_chunk = speech.RecognitionAudio(content=content)
                config = speech.RecognitionConfig(
                    encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                    sample_rate_hertz=16000,
                    language_code=language_code,
                    enable_automatic_punctuation=True,
                )
                
                response = self.speech_client.recognize(config=config, audio=audio_chunk)
                
                for result in response.results:
                    full_transcript += result.alternatives[0].transcript + " "
                    
            finally:
                # 임시 파일 삭제
                if os.path.exists(chunk_path):
                    os.remove(chunk_path)
        
        return full_transcript.strip()
    
    def extract_video_transcript(self, video_url: str, language_code: str = 'ko-KR') -> str:
        """
        YouTube 영상에서 전체 텍스트 추출 (다운로드 -> 변환 -> STT)
        
        Args:
            video_url: YouTube 영상 URL
            language_code: 언어 코드
            
        Returns:
            추출된 텍스트
        """
        try:
            # 1. 오디오 다운로드
            print(f"영상 다운로드 중: {video_url}")
            audio_path = self.download_audio(video_url)
            
            # 2. WAV로 변환
            print("오디오 형식 변환 중...")
            wav_path = self.convert_to_wav(audio_path)
            
            # 3. Speech-to-Text
            print("음성을 텍스트로 변환 중...")
            transcript = self.transcribe_audio(wav_path, language_code)
            
            # 4. 임시 파일 정리
            if os.path.exists(audio_path):
                os.remove(audio_path)
            if os.path.exists(wav_path):
                os.remove(wav_path)
            
            return transcript
            
        except Exception as e:
            raise Exception(f"영상 텍스트 추출 실패: {str(e)}")


class YouTubeDataExtractor:
    """YouTube Data API v3를 사용한 메타데이터 및 댓글 추출"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Args:
            api_key: YouTube Data API v3 키
        """
        self.api_key = api_key or os.getenv('YOUTUBE_API_KEY') or os.getenv('GOOGLE_API_KEY')
        if not self.api_key:
            raise ValueError("YouTube API 키가 필요합니다. YOUTUBE_API_KEY 또는 GOOGLE_API_KEY 환경변수를 설정하세요.")
        
        self.youtube = build('youtube', 'v3', developerKey=self.api_key)
    
    def get_video_metadata(self, video_id: str) -> Dict:
        """
        영상의 메타데이터 가져오기
        
        Args:
            video_id: YouTube 비디오 ID
            
        Returns:
            메타데이터 딕셔너리 (제목, 설명, 조회수, 좋아요 등)
        """
        request = self.youtube.videos().list(
            part='snippet,statistics,contentDetails',
            id=video_id
        )
        response = request.execute()
        
        if not response['items']:
            raise ValueError(f"비디오를 찾을 수 없습니다: {video_id}")
        
        video = response['items'][0]
        
        return {
            'video_id': video_id,
            'title': video['snippet']['title'],
            'description': video['snippet']['description'],
            'channel_title': video['snippet']['channelTitle'],
            'published_at': video['snippet']['publishedAt'],
            'view_count': int(video['statistics'].get('viewCount', 0)),
            'like_count': int(video['statistics'].get('likeCount', 0)),
            'comment_count': int(video['statistics'].get('commentCount', 0)),
            'duration': video['contentDetails']['duration'],
            'tags': video['snippet'].get('tags', []),
        }
    
    def get_video_comments(self, video_id: str, max_results: int = 100) -> List[Dict]:
        """
        영상의 댓글 가져오기
        
        Args:
            video_id: YouTube 비디오 ID
            max_results: 가져올 최대 댓글 수
            
        Returns:
            댓글 리스트 (각 댓글은 딕셔너리)
        """
        comments = []
        
        try:
            request = self.youtube.commentThreads().list(
                part='snippet',
                videoId=video_id,
                maxResults=min(max_results, 100),  # API 제한
                order='relevance',  # 관련성 높은 순
                textFormat='plainText'
            )
            
            while request and len(comments) < max_results:
                response = request.execute()
                
                for item in response['items']:
                    comment = item['snippet']['topLevelComment']['snippet']
                    comments.append({
                        'author': comment['authorDisplayName'],
                        'text': comment['textDisplay'],
                        'like_count': comment['likeCount'],
                        'published_at': comment['publishedAt'],
                        'reply_count': item['snippet']['totalReplyCount'],
                    })
                
                # 다음 페이지
                if 'nextPageToken' in response and len(comments) < max_results:
                    request = self.youtube.commentThreads().list(
                        part='snippet',
                        videoId=video_id,
                        pageToken=response['nextPageToken'],
                        maxResults=min(max_results - len(comments), 100),
                        order='relevance',
                        textFormat='plainText'
                    )
                else:
                    break
            
            return comments
            
        except Exception as e:
            # 댓글이 비활성화된 경우 등
            print(f"댓글 가져오기 실패: {str(e)}")
            return []
