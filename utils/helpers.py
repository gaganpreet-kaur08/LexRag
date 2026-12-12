import os
import re


class Helpers:

    # ===========================
    # Save Uploaded File
    # ===========================
    @staticmethod
    def save_uploaded_file(uploaded_file):
        os.makedirs("temp", exist_ok=True)
        file_path = os.path.join("temp", uploaded_file.name)

        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        return file_path

    # ===========================
    # Clean Extracted Text
    # ===========================
    @staticmethod
    def clean_text(text):
        if not text:
            return ""
        return re.sub(r"\s+", " ", text).strip()

    # ===========================
    # Extract Case Name (Robust)
    # ===========================
    @staticmethod
    def extract_case_name(text, file_name=None):
        if text:
            # Try case line pattern like "Case: Asha Mehta v. Northstar" stopping before Case No, Date, etc.
            case_label_match = re.search(r"Case\s*:\s*(.*?)(?=\s*(?:Case\s*No|Date\s*of|Date\s*:|Judgment|Court)|\n|\r|$)", text, re.IGNORECASE)
            if case_label_match:
                candidate = case_label_match.group(1).strip()
                if candidate and len(candidate) < 150:
                    return candidate

            # Try common case name formats (e.g., Party A v. Party B)
            patterns = [
                r"([A-Z][A-Za-z0-9\s,\.]+\s+(?:v|vs|versus|v/s)\.?\s+[A-Z][A-Za-z0-9\s,\.]+(?:\(\d{4}\))?)",
                r"([A-Z][A-Za-z\s]+v\.?\s[A-Z][A-Za-z\s]+?\(\d{4}\))",
                r"([A-Z][A-Za-z\s]+vs\.?\s[A-Z][A-Za-z\s]+?\(\d{4}\))",
            ]

            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    res = match.group(1).strip()
                    if len(res) > 3 and len(res) < 120:
                        return res

            # Fallback: find first line containing "vs" or " v " or "versus"
            for line in text.split("\n"):
                lower_line = line.lower()
                if " vs " in lower_line or " v. " in lower_line or " versus " in lower_line or " v/s " in lower_line:
                    cleaned = line.strip()
                    if len(cleaned) < 120:
                        return cleaned

        # Fallback to file_name if available
        if file_name:
            base = os.path.splitext(os.path.basename(file_name))[0]
            clean_name = base.replace("_", " ").replace("-", " ").strip()
            if clean_name:
                return clean_name.title()

        return "Unknown Case"

    # ===========================
    # Extract Year
    # ===========================
    @staticmethod
    def extract_year(text):
        if not text:
            return "Unknown"

        match = re.search(r"\((\d{4})\)", text)
        if match:
            return match.group(1)

        match2 = re.search(r"\b(19\d{2}|20\d{2})\b", text)
        if match2:
            return match2.group(1)

        return "Unknown"