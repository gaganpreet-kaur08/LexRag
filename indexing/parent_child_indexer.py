import re
from langchain_core.documents import Document


class ParentChildIndexer:

    SECTION_PATTERNS = {
        "facts": r"(Facts.*?)(?=Legal Issue|Arguments|Reasoning|Judgment|$)",
        "legal_issue": r"(Legal Issue.*?)(?=Arguments|Reasoning|Judgment|$)",
        "arguments": r"(Arguments.*?)(?=Reasoning|Judgment|$)",
        "reasoning": r"(Reasoning.*?)(?=Judgment|$)",
        "judgment": r"(Judgment.*?$)"
    }

    @staticmethod
    def chunk_text(text, chunk_size=1000, chunk_overlap=150):
        chunks = []
        start = 0
        text_len = len(text)
        while start < text_len:
            end = min(start + chunk_size, text_len)
            chunks.append(text[start:end])
            if end == text_len:
                break
            start += (chunk_size - chunk_overlap)
        return chunks

    @staticmethod
    def split_into_sections(text, case_name, year):
        documents = []

        if not text:
            return documents

        for section, pattern in ParentChildIndexer.SECTION_PATTERNS.items():
            matches = re.findall(pattern, text, re.DOTALL | re.IGNORECASE)

            for match in matches:
                content = match.strip()
                if content:
                    documents.append(
                        Document(
                            page_content=content,
                            metadata={
                                "case_name": case_name,
                                "section": section,
                                "year": year,
                                "source": f"{case_name}_{section}"
                            }
                        )
                    )

        total_extracted = sum(len(d.page_content) for d in documents)
        if len(documents) == 0 or total_extracted < len(text) * 0.3:
            documents = []
            chunks = ParentChildIndexer.chunk_text(text, chunk_size=1000, chunk_overlap=150)
            for idx, chunk in enumerate(chunks):
                sec_name = f"section_{idx + 1}"
                documents.append(
                    Document(
                        page_content=chunk.strip(),
                        metadata={
                            "case_name": case_name,
                            "section": sec_name,
                            "year": year,
                            "source": f"{case_name}_{sec_name}"
                        }
                    )
                )

        return documents