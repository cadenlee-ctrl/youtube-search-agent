"""
Notion 직접 저장 - REST API 사용
MCP 서버 없이 직접 Notion API 호출
"""

import os
import requests
from typing import Dict, Optional


def save_analysis_to_notion(
    result,
    database_url = None
):
    """
    YouTube 분석 결과를 Notion에 직접 저장 (REST API)
    
    Args:
        result: summarize_youtube_video의 결과 딕셔너리
        database_url: Notion 데이터베이스 URL (선택)
        
    Returns:
        저장 결과 딕셔너리 (success, url, message)
    """
    from .notion_saver import save_to_notion
    
    print(f"\n📝 Notion에 저장 중...")
    
    try:
        # Notion 데이터 생성
        if 'notion_data' in result:
            notion_data = result['notion_data']
        else:
            notion_data = save_to_notion(result, database_url)
        
        title = notion_data['title']
        content = notion_data['content']
        
        print(f"   제목: {title}")
        print(f"   내용: {len(content)}자")
        
        # 환경변수
        notion_token = os.getenv("NOTION_TOKEN")
        parent_page_id = os.getenv("NOTION_PARENT_PAGE_ID")
        
        if not notion_token:
            return {
                "success": False,
                "error": "NOTION_TOKEN 환경변수 필요",
                "message": "my_agent/.env 파일에 NOTION_TOKEN을 설정하세요"
            }
        
        if not parent_page_id:
            return {
                "success": False,
                "error": "NOTION_PARENT_PAGE_ID 환경변수 필요",
                "message": """
1. Notion에서 새 페이지 생성
2. 페이지 URL에서 ID 복사 (예: abc123...)
3. 설정: $env:NOTION_PARENT_PAGE_ID="복사한ID"
4. 페이지 설정 → Connections → integration 연결
                """.strip()
            }
        
        # 내용 분할 (1900자)
        chunks = []
        remaining = content
        while remaining:
            if len(remaining) <= 1900:
                chunks.append(remaining)
                break
            split_pos = remaining.rfind('\n', 0, 1900)
            if split_pos == -1:
                split_pos = 1900
            chunks.append(remaining[:split_pos])
            remaining = remaining[split_pos:].lstrip()
        
        print(f"   블록: {len(chunks)}개")
        
        headers = {
            "Authorization": f"Bearer {notion_token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28"
        }
        
        # parent 설정 (선택사항)
        page_data = {
            "properties": {
                "title": {"title": [{"text": {"content": title[:100]}}]}
            },
            "children": [
                {
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {"rich_text": [{"text": {"content": chunk}}]}
                }
                for chunk in chunks[:100]
            ]
        }
        
        # 부모 페이지 지정 (있으면)
        if parent_page_id:
            page_data["parent"] = {"type": "page_id", "page_id": parent_page_id.replace("-", "")}
        
        print(f"   🚀 API 호출...")
        response = requests.post(
            "https://api.notion.com/v1/pages",
            headers=headers,
            json=page_data,
            timeout=30
        )
        
        if response.status_code == 200:
            page_url = response.json().get('url', '')
            print(f"   ✅ 성공!")
            print(f"   URL: {page_url}")
            return {
                "success": True,
                "url": page_url,
                "message": f"Notion 페이지 생성 완료: {page_url}"
            }
        else:
            error_msg = response.json().get('message', response.text)
            print(f"   ❌ 실패: {error_msg[:200]}")
            return {
                "success": False,
                "error": error_msg,
                "message": f"Notion API 오류: {error_msg[:200]}"
            }
            
    except Exception as e:
        print(f"   ❌ 예외: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "message": f"Notion 저장 실패: {str(e)}"
        }
    """
    YouTube 분석 결과를 Notion MCP 서버를 통해 저장
    
    Args:
        result: summarize_youtube_video의 결과 딕셔너리
        database_url: Notion 데이터베이스 URL (선택)
        
    Returns:
        저장 결과 (success, message)
    """
    from .notion_saver import save_to_notion
    
    print(f"\n📝 Notion MCP 서버로 저장 중...")
    
    try:
        # Notion 데이터 생성
        if 'notion_data' in result:
            notion_data = result['notion_data']
        else:
            notion_data = save_to_notion(result, database_url)
        
        title = notion_data['title']
        content = notion_data['content']
        
        print(f"   제목: {title}")
        print(f"   내용: {len(content)}자")
        
        # 환경변수에서 토큰 읽기
        notion_token = os.getenv("NOTION_TOKEN", "ntn_b19411579791Jgov3kjhjlzW14ch96GMXYei2lx2aw05CX")
        
        # MCP 서버 실행 명령
        cmd = ["npx", "-y", "@notionhq/notion-mcp-server"]
        
        print(f"   🚀 MCP 서버 시작...")
        
        # MCP 서버 프로세스 시작 (Windows에서는 shell=True 필요)
        process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            errors='replace',  # 디코딩 에러 무시
            shell=True,
            env={**os.environ, "NOTION_TOKEN": notion_token}
        )
        
        # 1. 초기화 요청
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "youtube-agent",
                    "version": "1.0.0"
                }
            }
        }
        
        print(f"   📡 초기화 요청...")
        process.stdin.write(json.dumps(init_request) + "\n")
        process.stdin.flush()
        
        # 초기화 응답 읽기
        init_response = process.stdout.readline()
        print(f"   ✅ 초기화 완료")
        
        # 2. 사용 가능한 tool 목록 조회
        list_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        }
        
        print(f"   🔍 사용 가능한 도구 조회...")
        process.stdin.write(json.dumps(list_request) + "\n")
        process.stdin.flush()
        
        # tool 목록 응답 읽기
        list_response = process.stdout.readline()
        tools_data = json.loads(list_response) if list_response else {}
        tools = tools_data.get("result", {}).get("tools", [])
        
        if not tools:
            print(f"   ❌ tool 목록이 비어있습니다")
            process.kill()
            return {"success": False, "error": "No tools available"}
        
        print(f"   📋 사용 가능한 도구 개수: {len(tools)}")
        
        # 환경변수에서 부모 페이지 ID 읽기
        parent_page_id = os.getenv("NOTION_PARENT_PAGE_ID")
        if not parent_page_id:
            print(f"   ❌ NOTION_PARENT_PAGE_ID 환경변수가 필요합니다")
            process.kill()
            return {
                "success": False,
                "error": "NOTION_PARENT_PAGE_ID 환경변수를 설정하세요",
                "message": '$env:NOTION_PARENT_PAGE_ID="your-page-id"'
            }
        
        print(f"   🎯 사용할 도구: API-post-page")
        
        # 테스트용 간단한 데이터
        print(f"   🧪 테스트 모드: 간단한 데이터로 테스트")
        title = "테스트 페이지"
        content = "이것은 MCP 테스트입니다.\n\n잘 작동하나요?"
        
        # # 실제 데이터 (주석처리)
        # chunks = []
        # remaining = content
        # while remaining:
        #     if len(remaining) <= 1900:
        #         chunks.append(remaining)
        #         break
        #     split_pos = remaining.rfind('\n', 0, 1900)
        #     if split_pos == -1:
        #         split_pos = 1900
        #     chunks.append(remaining[:split_pos])
        #     remaining = remaining[split_pos:].lstrip()
        
        # 3. 페이지 생성 요청 (Notion API 스키마에 정확히 맞춤)
        create_request = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "API-post-page",
                "arguments": {
                    "parent": {
                        "page_id": parent_page_id.replace("-", "")
                    },
                    "properties": {
                        "title": {
                            "title": [{"text": {"content": title}}]
                        }
                    },
                    "children": [
                        json.dumps({
                            "object": "block",
                            "type": "paragraph",
                            "paragraph": {"rich_text": [{"text": {"content": content}}]}
                        })
                    ]
                }
            }
        }
        
        print(f"   📄 페이지 생성 요청...")
        print(f"   📦 요청 데이터 크기: {len(json.dumps(create_request))} bytes")
        
        # 요청 내용 출력 (디버깅용)
        print(f"   📋 요청 내용 미리보기:")
        print(f"      parent.page_id: {parent_page_id}")
        print(f"      title: {title}")
        print(f"      content: {content[:50]}...")
        
        process.stdin.write(json.dumps(create_request) + "\n")
        process.stdin.flush()
        
        # stderr도 비동기로 읽기
        import threading
        stderr_lines = []
        
        def read_stderr():
            while True:
                line = process.stderr.readline()
                if not line:
                    break
                stderr_lines.append(line)
                print(f"   [stderr] {line.strip()}")
        
        stderr_thread = threading.Thread(target=read_stderr)
        stderr_thread.daemon = True
        stderr_thread.start()
        
        # 응답 읽기 (10초 타임아웃)
        print(f"   ⏳ 응답 대기 중...")
        try:
            import threading
            
            response_container = [None]
            error_container = [None]
            
            def read_response():
                try:
                    response_container[0] = process.stdout.readline()
                except Exception as e:
                    error_container[0] = str(e)
            
            read_thread = threading.Thread(target=read_response)
            read_thread.daemon = True
            read_thread.start()
            read_thread.join(timeout=10)
            
            if read_thread.is_alive():
                # 타임아웃
                print(f"   ⏱️  10초 타임아웃!")
                stderr_output = process.stderr.read() if process.poll() is None else ""
                process.kill()
                return {
                    "success": False,
                    "error": "MCP 서버 응답 타임아웃 (10초)",
                    "stderr": stderr_output[:500] if stderr_output else "No stderr"
                }
            
            if error_container[0]:
                print(f"   ❌ 읽기 에러: {error_container[0]}")
                stderr_output = process.stderr.read()
                process.kill()
                return {
                    "success": False,
                    "error": f"응답 읽기 실패: {error_container[0]}",
                    "stderr": stderr_output[:500]
                }
            
            create_response = response_container[0]
            if not create_response:
                stderr_output = process.stderr.read()
                print(f"   ❌ 응답 없음")
                print(f"   stderr: {stderr_output[:500]}")
                process.kill()
                return {
                    "success": False,
                    "error": "MCP 서버 응답 없음",
                    "stderr": stderr_output[:500]
                }
            
            result_data = json.loads(create_response)
            print(f"   📥 응답 받음!")
        except Exception as read_error:
            print(f"   ❌ 응답 처리 실패: {read_error}")
            stderr_output = process.stderr.read() if process.poll() is None else ""
            process.kill()
            return {
                "success": False,
                "error": f"응답 처리 실패: {read_error}",
                "stderr": stderr_output[:500] if stderr_output else "No stderr"
            }
        
        # 프로세스 종료
        process.stdin.close()
        process.wait(timeout=5)
        
        if "result" in result_data:
            print(f"   ✅ 페이지 생성 완료!")
            return {
                "success": True,
                "message": "Notion 페이지가 생성되었습니다!",
                "data": result_data["result"]
            }
        else:
            error = result_data.get("error", {})
            error_msg = error.get("message", "알 수 없는 오류")
            print(f"   ❌ 실패: {error_msg}")
            return {
                "success": False,
                "error": error_msg,
                "message": f"MCP 오류: {error_msg}"
            }
            
    except subprocess.TimeoutExpired:
        process.kill()
        return {
            "success": False,
            "error": "MCP 서버 응답 시간 초과",
            "message": "서버가 응답하지 않습니다"
        }
    except Exception as e:
        print(f"   ❌ 예외: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "message": f"MCP 통신 실패: {str(e)}"
        }

