"""
Logger 유틸리티

통합 로깅 설정
"""

import logging
import sys
from pathlib import Path
from datetime import datetime

# 로그 디렉토리 생성
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

# 로그 파일명 (날짜별)
log_file = log_dir / f"auto_video_{datetime.now().strftime('%Y%m%d')}.log"

# 로그 포맷
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# 루트 로거 설정
logging.basicConfig(
    level=logging.INFO,
    format=LOG_FORMAT,
    datefmt=DATE_FORMAT,
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)


def get_logger(name: str) -> logging.Logger:
    """
    로거 인스턴스 가져오기
    
    Args:
        name: 로거 이름 (일반적으로 __name__)
        
    Returns:
        Logger 인스턴스
    """
    return logging.getLogger(name)
