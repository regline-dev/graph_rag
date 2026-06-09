import json
import os
import sys
from urllib import error, request

from dotenv import load_dotenv
from neo4j import GraphDatabase

# OpenAI (미사용)
# from langchain_openai import ChatOpenAI

load_dotenv()


def test_neo4j_connection() -> None:
    """Neo4j Desktop 인스턴스 연결을 확인합니다."""
    neo4j_uri = os.getenv("NEO4J_URI")
    neo4j_username = os.getenv("NEO4J_USERNAME")
    neo4j_password = os.getenv("NEO4J_PASSWORD")

    if not all([neo4j_uri, neo4j_username, neo4j_password]):
        raise ValueError(
            "Neo4j 환경변수(NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD)를 .env에 설정하세요."
        )

    driver = GraphDatabase.driver(
        neo4j_uri,
        auth=(neo4j_username, neo4j_password),
    )
    try:
        driver.verify_connectivity()
        print("Neo4j 연결 성공!")
    finally:
        driver.close()


def test_ollama_connection() -> None:
    """로컬 Ollama 서버와 모델 설치 여부를 확인합니다."""
    ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    ollama_model = os.getenv("OLLAMA_MODEL", "llama3.2")

    try:
        with request.urlopen(f"{ollama_base_url}/api/tags", timeout=10) as response:
            tags_payload = json.loads(response.read().decode())
    except error.URLError as exc:
        raise ConnectionError(
            f"Ollama 연결 실패 ({ollama_base_url}). Ollama 앱이 실행 중인지 확인하세요."
        ) from exc

    installed_models = [model.get("name", "") for model in tags_payload.get("models", [])]
    model_is_ready = any(ollama_model in name for name in installed_models)

    if model_is_ready:
        print(f"Ollama 연결 성공! (모델: {ollama_model})")
        return

    available_models = ", ".join(installed_models) or "(없음)"
    raise RuntimeError(
        f"Ollama는 연결되었으나 '{ollama_model}' 모델이 없습니다. "
        f"설치: ollama pull {ollama_model}\n"
        f"  사용 가능 모델: {available_models}"
    )


# OpenAI (미사용) — 연결 테스트 예시
# openai_api_key = os.getenv("OPENAI_API_KEY")
# openai_model = os.getenv("OPENAI_MODEL", "gpt-5.5")
# llm = ChatOpenAI(model=openai_model, api_key=openai_api_key, temperature=0)
# print("OpenAI:", llm.invoke("ping").content)


if __name__ == "__main__":
    try:
        test_neo4j_connection()
        test_ollama_connection()
    except (ValueError, ConnectionError, RuntimeError) as exc:
        print(exc)
        sys.exit(1)
