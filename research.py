
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("GROQ_API_KEY not found. Check your .env file.")

client = Groq(api_key=API_KEY)

MODEL = "openai/gpt-oss-20b"


def generate_research_report(question, sources):

    if not sources:
        return "No research sources available. Please try another question."

    source_text = ""

    for i, source in enumerate(sources, 1):
        source_text += f"""
Source [{i}]
Title: {source['title']}
URL: {source['url']}
Information: {source['snippet']}
"""

    prompt = f"""
You are an intelligent AI Research Assistant.

Research Question:
{question}

Available Web Sources:
{source_text}

Instructions:
1. Analyze the provided sources carefully.
2. Write a clear and informative research report.
3. Include an introduction.
4. Explain the important findings using headings.
5. Include key points and a conclusion.
6. Add source citations like [1], [2] wherever relevant.
7. Never invent facts or citations.
8. Mention when the available sources do not provide enough information.
9. Keep the language professional and easy to understand.

Generate the research report.
"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            max_completion_tokens=3000
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"AI generation error: {e}"


if __name__ == "__main__":
    from search import search_web

    question = input("Enter your research question: ")

    print("\nSearching the web...")
    sources = search_web(question)

    print(f"Found {len(sources)} sources.")

    print("\nGenerating AI research report...\n")

    report = generate_research_report(question, sources)

    print("=" * 60)
    print("AI RESEARCH REPORT")
    print("=" * 60)
    print(report)

    print("\nRESEARCH SOURCES")

    for i, source in enumerate(sources, 1):
        print(f"\n[{i}] {source['title']}")
        print(source['url'])
