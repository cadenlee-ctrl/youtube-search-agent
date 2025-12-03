"""
Content Tools - 콘텐츠 제작 도구
순수 Python 함수
"""

import os
import json
from typing import List
from datetime import datetime
from pathlib import Path

# Google Cloud 환경 변수 설정 (모듈 로드 시 적용)
if not os.getenv("GOOGLE_CLOUD_PROJECT"):
    os.environ["GOOGLE_CLOUD_PROJECT"] = "gemini-api2-471703"
if not os.getenv("GOOGLE_CLOUD_REGION"):
    os.environ["GOOGLE_CLOUD_REGION"] = "us-central1"


def generate_video_script(news_title: str, news_content: str, target_duration: int = 90) -> dict:
    """
    뉴스를 영상 스크립트로 변환
    
    Args:
        news_title: 뉴스 제목
        news_content: 뉴스 본문
        target_duration: 목표 길이 (초)
        
    Returns:
        스크립트 데이터
    """
    print(f"✍️ 스크립트 생성 중: {news_title}")
    
    script = {
        "intro": f"안녕하세요! 오늘은 {news_title}에 대해 알아보겠습니다.",
        "main_points": [
            f"첫 번째, {news_title}의 핵심 내용입니다.",
            "두 번째, 관련된 배경을 살펴보겠습니다.",
            "세 번째, 앞으로의 전망을 알아보겠습니다."
        ],
        "outro": "이상 경제 뉴스였습니다. 구독과 좋아요 부탁드립니다!",
        "full_script": f"안녕하세요! 오늘은 {news_title}에 대해 알아보겠습니다. {news_content[:100]}... 이상 경제 뉴스였습니다. 구독과 좋아요 부탁드립니다!",
        "keywords": ["경제", "뉴스", news_title.split()[0] if news_title else "경제"]
    }
    
    print("✅ 스크립트 생성 완료")
    return script


def generate_voice(script: str, voice_id: str = "ko-KR-Neural2-A", speed: float = 1.0) -> dict:
    """
    TTS 음성 파일 생성 (Google Cloud TTS)
    
    Args:
        script: 변환할 텍스트
        voice_id: 음성 ID
        speed: 속도
        
    Returns:
        audio_path 포함 딕셔너리
    """
    print("🎤 TTS 음성 생성 중...")
    
    try:
        from google.cloud import texttospeech
        
        output_dir = Path("output/audio")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        audio_path = output_dir / f"tts_{timestamp}.mp3"
        
        # Google Cloud TTS 클라이언트 생성
        client = texttospeech.TextToSpeechClient()
        
        synthesis_input = texttospeech.SynthesisInput(text=script)
        voice = texttospeech.VoiceSelectionParams(
            language_code="ko-KR",
            name=voice_id
        )
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=speed
        )
        
        response = client.synthesize_speech(
            input=synthesis_input,
            voice=voice,
            audio_config=audio_config
        )
        
        # 오디오 파일 저장
        with open(audio_path, "wb") as out:
            out.write(response.audio_content)
        
        # 오디오 길이 계산
        from mutagen.mp3 import MP3
        audio = MP3(str(audio_path))
        duration = int(audio.info.length)
        
        print(f"✅ 음성 생성 완료: {audio_path} ({duration}초)")
        
        return {
            "audio_path": str(audio_path),
            "duration": duration,
            "voice_id": voice_id
        }
        
    except Exception as e:
        print(f"⚠️ Google TTS 실패, 더미 파일 생성: {e}")
        
        # 더미 파일 생성
        output_dir = Path("output/audio")
        output_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        audio_path = output_dir / f"tts_{timestamp}.txt"
        
        with open(audio_path, "w", encoding="utf-8") as f:
            f.write(f"TTS Script:\n{script}")
        
        return {
            "audio_path": str(audio_path),
            "duration": 90,
            "voice_id": voice_id
        }


def fetch_stock_images(keywords: List[str], count: int = 5) -> dict:
    """
    Google Gen AI SDK로 이미지 생성 (Imagen 3.0)
    
    Args:
        keywords: 검색 키워드
        count: 이미지 개수
        
    Returns:
        image_paths 포함 딕셔너리
    """
    print(f"🖼️ Google Gen AI Imagen으로 이미지 생성 중: {keywords}")
    
    from google import genai
    from google.genai import types
    
    output_dir = Path("output/images")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    image_paths = []
    
    # Google Cloud 환경 변수 강제 설정 (Vertex AI 우선순위 문제 해결)
    os.environ["GOOGLE_CLOUD_PROJECT"] = "gemini-api2-471703"
    os.environ["GOOGLE_CLOUD_REGION"] = "us-central1"
    
    # Google Gen AI 클라이언트 초기화 (Vertex AI 모드)
    project_id = "gemini-api2-471703"
    location = "us-central1"
    
    print(f"  🔧 Project: {project_id}, Location: {location}")
    
    client = genai.Client(
        vertexai=True,
        project=project_id,
        location=location
    )
    
    # 각 키워드로 이미지 생성 (최대 2개로 제한)
    max_images = min(count, 2)  # Imagen API 할당량 제한으로 최대 2개
    for i, keyword in enumerate(keywords[:max_images]):
        prompt = f"3D animated illustration about {keyword}, Pixar Disney style, vibrant colors, cartoon characters, playful composition, cute and friendly design, stylized rendering, high quality animation style"
        
        print(f"  🎨 생성 중 (애니메이션 스타일): {keyword}...")
        
        try:
            # 이미지 생성 (새로운 Google Gen AI SDK)
            response = client.models.generate_images(
                model='imagen-3.0-generate-001',
                prompt=prompt,
                config=types.GenerateImagesConfig(
                    number_of_images=1,
                    aspect_ratio="16:9",
                    include_rai_reason=True,
                    output_mime_type='image/png',
                ),
            )
            
            # 첫 번째 이미지 저장
            if response.generated_images and len(response.generated_images) > 0:
                generated_image = response.generated_images[0]
                
                img_path = output_dir / f"imagen_{keyword.replace(' ', '_')}_{i+1}.png"
                
                # PIL Image로 저장
                generated_image.image.save(img_path)
                image_paths.append(str(img_path))
                
                print(f"  ✅ 생성 완료: {keyword}")
            else:
                raise Exception("생성된 이미지가 없습니다")
                
        except Exception as e:
            print(f"  ❌ {keyword} 생성 실패: {e}")
            raise Exception(f"이미지 생성 실패: {keyword}")
    
    print(f"✅ {len(image_paths)}개 이미지 생성 완료")
    
    return {
        "image_paths": image_paths,
        "count": len(image_paths),
        "keywords": keywords
    }
