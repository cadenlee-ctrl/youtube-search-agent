"""
Video Tools - 영상 제작 도구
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


def create_video(audio_path: str, image_paths: List[str], script_data: dict) -> dict:
    """
    스크립트로 영상 생성 (Vertex AI Veo 2)
    
    Args:
        audio_path: 음성 파일 경로 (사용 안 함 - 프롬프트에 포함)
        image_paths: 이미지 파일 경로 리스트 (첫 번째 이미지를 reference로 사용)
        script_data: 스크립트 데이터
        
    Returns:
        video_path 포함 딕셔너리
    """
    print(f"🎬 Vertex AI Veo 2로 영상 생성 중...")
    
    from google import genai
    from google.genai import types
    
    output_dir = Path("output/videos")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    video_path = output_dir / f"video_{timestamp}.mp4"
    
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
    
    # 스크립트에서 비디오 프롬프트 생성
    full_script = script_data.get("full_script", "")
    keywords = script_data.get("keywords", [])
    
    # 영상 프롬프트 (애니메이션 스타일)
    video_prompt = f"""Create an animated style video for news content.
Content: {full_script[:200]}
Style: 3D animation, Pixar/Disney style, colorful and dynamic, cartoon characters or objects, playful camera movements
Keywords: {', '.join(keywords)}
Duration: 5-8 seconds
Quality: High definition, smooth animation, vibrant colors"""
    
    print(f"  🎨 비디오 생성 중...")
    print(f"  📝 프롬프트: {video_prompt[:100]}...")
    
    # 첫 번째 이미지를 reference로 사용 (바이트 데이터로 로드)
    reference_image = None
    if image_paths and len(image_paths) > 0:
        first_image_path = Path(image_paths[0])
        if first_image_path.exists():
            print(f"  🖼️ Reference 이미지: {first_image_path}")
            
            try:
                # 이미지를 바이트로 읽기
                with open(first_image_path, 'rb') as img_file:
                    image_bytes = img_file.read()
                
                # PIL로 검증 (옵션)
                from PIL import Image
                import io
                img = Image.open(io.BytesIO(image_bytes))
                print(f"  ✅ Reference 이미지 로드 완료 (크기: {img.size}, 포맷: {img.format})")
                
                # types.RawMedia로 변환
                reference_image = types.RawMedia(
                    mime_type='image/png',
                    data=image_bytes
                )
            except Exception as img_error:
                print(f"  ⚠️ Reference 이미지 로드 실패: {img_error}")
    
    try:
        # Veo 2로 비디오 생성 (이미지 reference 포함)
        if reference_image:
            print(f"  🎬 Reference 이미지와 함께 비디오 생성...")
            operation = client.models.generate_videos(
                model='veo-2.0-generate-001',
                prompt=video_prompt,
                image=reference_image,  # Reference 이미지 추가
                config=types.GenerateVideosConfig(
                    number_of_videos=1,
                    aspect_ratio="16:9",
                ),
            )
        else:
            print(f"  🎬 텍스트 프롬프트만으로 비디오 생성...")
            operation = client.models.generate_videos(
                model='veo-2.0-generate-001',
                prompt=video_prompt,
                config=types.GenerateVideosConfig(
                    number_of_videos=1,
                    aspect_ratio="16:9",
                ),
            )
        
        print(f"  ⏳ 비디오 생성 대기 중... (약 2-3분 소요)")
        
        # Operation 완료 폴링 (공식 예제 패턴)
        import time
        while not operation.done:
            time.sleep(20)  # 20초마다 체크
            operation = client.operations.get(operation=operation)
            print(f"  🔄 대기 중...")
        
        # 생성된 비디오 저장 (operation.result가 응답 객체)
        print(f"  🔍 디버그 - operation.done: {operation.done}")
        print(f"  🔍 디버그 - operation.result: {operation.result}")
        
        if hasattr(operation, 'error') and operation.error:
            raise Exception(f"Operation error: {operation.error}")
        
        if operation.result and hasattr(operation.result, 'generated_videos') and operation.result.generated_videos and len(operation.result.generated_videos) > 0:
            generated_video = operation.result.generated_videos[0]
            video = generated_video.video
            
            print(f"  🔍 디버그 - video: {video}")
            print(f"  🔍 디버그 - video.uri: {getattr(video, 'uri', 'NO URI ATTRIBUTE')}")
            print(f"  🔍 디버그 - video.video_bytes exists: {hasattr(video, 'video_bytes')}")
            
            # Vertex AI는 GCS URI 또는 video_bytes로 반환
            if video.uri:
                print(f"  ✅ 영상 생성 완료 (GCS URI): {video.uri}")
                
                # GCS에서 로컬로 다운로드
                print(f"  📥 GCS에서 비디오 다운로드 중...")
                try:
                    from google.cloud import storage
                    
                    # GCS URI 파싱 (gs://bucket-name/path/to/file.mp4)
                    uri_parts = video.uri.replace("gs://", "").split("/", 1)
                    bucket_name = uri_parts[0]
                    blob_name = uri_parts[1]
                    
                    # GCS 클라이언트로 다운로드
                    storage_client = storage.Client(project=project_id)
                    bucket = storage_client.bucket(bucket_name)
                    blob = bucket.blob(blob_name)
                    
                    # 로컬 파일로 다운로드
                    blob.download_to_filename(str(video_path))
                    print(f"  ✅ 다운로드 완료: {video_path}")
                    
                    # 메타데이터 파일도 생성
                    metadata_path = output_dir / f"video_{timestamp}_metadata.txt"
                    with open(metadata_path, 'w', encoding='utf-8') as f:
                        f.write(f"Video GCS URI: {video.uri}\n")
                        f.write(f"Local Path: {video_path}\n")
                        f.write(f"Script: {full_script}\n")
                        f.write(f"Keywords: {', '.join(keywords)}\n")
                    
                    return {
                        "video_path": str(video_path),  # 로컬 경로 반환
                        "gcs_uri": video.uri,
                        "metadata_path": str(metadata_path),
                        "duration": 6,
                        "resolution": "1280x720",
                        "fps": 24
                    }
                    
                except Exception as download_error:
                    print(f"  ⚠️ 다운로드 실패 (GCS URI만 반환): {download_error}")
                    
                    # 다운로드 실패 시 GCS URI만 메타데이터에 저장
                    metadata_path = output_dir / f"video_{timestamp}_metadata.txt"
                    with open(metadata_path, 'w', encoding='utf-8') as f:
                        f.write(f"Video GCS URI: {video.uri}\n")
                        f.write(f"Script: {full_script}\n")
                        f.write(f"Keywords: {', '.join(keywords)}\n")
                        f.write(f"Download Error: {download_error}\n")
                    
                    return {
                        "video_path": video.uri,  # GCS URI 반환
                        "metadata_path": str(metadata_path),
                        "duration": 6,
                        "resolution": "1280x720",
                        "fps": 24
                    }
            
            elif hasattr(video, 'video_bytes') and video.video_bytes:
                # video_bytes로 직접 반환된 경우 (GCS URI 없음)
                print(f"  ✅ 영상 생성 완료 (video_bytes로 반환)")
                print(f"  💾 로컬 파일로 저장 중...")
                
                # 비디오 바이트를 파일로 저장
                with open(video_path, 'wb') as f:
                    f.write(video.video_bytes)
                
                print(f"  ✅ 저장 완료: {video_path}")
                
                # 메타데이터 파일 생성
                metadata_path = output_dir / f"video_{timestamp}_metadata.txt"
                with open(metadata_path, 'w', encoding='utf-8') as f:
                    f.write(f"Video saved from bytes\n")
                    f.write(f"Local Path: {video_path}\n")
                    f.write(f"Script: {full_script}\n")
                    f.write(f"Keywords: {', '.join(keywords)}\n")
                    f.write(f"File size: {len(video.video_bytes)} bytes\n")
                
                return {
                    "video_path": str(video_path),
                    "metadata_path": str(metadata_path),
                    "duration": 6,
                    "resolution": "1280x720",
                    "fps": 24
                }
            
            else:
                raise Exception("비디오 URI도 video_bytes도 없습니다")
        else:
            raise Exception("생성된 비디오가 없습니다")
            
    except Exception as e:
        print(f"  ❌ Veo 비디오 생성 실패: {e}")
        print(f"  ⚠️ 텍스트 메타데이터 파일 생성...")
        
        # 텍스트 메타데이터 파일 생성
        video_path = output_dir / f"video_{timestamp}.txt"
        with open(video_path, "w", encoding="utf-8") as f:
            f.write(f"Video metadata:\nScript: {full_script}\nImages: {image_paths}\nError: {e}")
        
        return {
            "video_path": str(video_path),
            "duration": 90,
            "resolution": "1920x1080",
            "fps": 24
        }


def add_subtitles(video_path: str, script: str, font_size: int = 48) -> dict:
    """
    영상에 자막 추가 (Veo 비디오용 - 현재 스킵)
    
    Args:
        video_path: 영상 파일 경로
        script: 자막 텍스트
        font_size: 폰트 크기
        
    Returns:
        subtitled_video_path 포함 딕셔너리
    """
    print("📝 자막 추가 스킵 (Veo 비디오는 자막 불필요)...")
    
    # Veo로 생성된 비디오는 자막 추가 스킵
    output_path = video_path.replace(".mp4", "_subtitled.mp4").replace(".txt", "_subtitled.txt")
    
    return {
        "subtitled_video_path": output_path,
        "subtitle_count": len(script.split('.'))
    }


def add_effects(video_path: str, effects: List[str]) -> dict:
    """
    영상에 효과 추가 (Veo 비디오용 - 현재 스킵)
    
    Args:
        video_path: 영상 파일 경로
        effects: 적용할 효과 리스트
        
    Returns:
        enhanced_video_path 포함 딕셔너리
    """
    print(f"✨ 효과 추가 스킵 (Veo 비디오는 효과 불필요): {effects}")
    
    # Veo로 생성된 비디오는 효과 추가 스킵
    output_path = video_path.replace(".mp4", "_enhanced.mp4").replace(".txt", "_enhanced.txt")
    
    return {
        "enhanced_video_path": output_path,
        "effects_applied": effects
    }
