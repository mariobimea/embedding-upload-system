"""
Document processor - Converts JSON documents into chunks with metadata.
This replicates the logic from your n8n workflow.
"""
import json
import re
from typing import List, Dict, Any


class DocumentProcessor:
    def __init__(self, max_length: int = 1200):
        self.max_length = max_length

    def split_text(self, text: str) -> List[str]:
        """
        Split text into chunks ≤ max_length, without cutting words.
        Same logic as your n8n code.
        """
        chunks = []
        start = 0

        while start < len(text):
            end = min(len(text), start + self.max_length)

            # If we're not at the end, find the last space before end
            if end < len(text):
                last_space = text.rfind(' ', start, end)
                if last_space > start:
                    end = last_space

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            start = end

        return chunks

    def process_json_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Process JSON file and return chunks with metadata.
        Replicates your n8n workflow logic exactly.
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        if not isinstance(data, list):
            raise ValueError("JSON file must contain an array of documents")

        return self.process_entries(data)

    def process_entries(self, raw_entries: List[Dict]) -> List[Dict[str, Any]]:
        """Process list of document entries into chunks."""
        results = []

        for entry in raw_entries:
            # Extract fields (same as n8n code)
            n_consulta = str(entry.get('NºConsulta', '')).strip()
            organo = str(entry.get('Órgano', '')).strip()
            fecha = str(entry.get('Fecha_salida', '')).strip()
            normativa = str(entry.get('Normativa', '')).strip()
            hechos = str(entry.get('Descripción_de_hechos', '')).strip()
            pregunta = str(entry.get('Cuestión_planteada', '')).strip()
            respuesta = str(entry.get('Contestación_completa', '')).strip()
            pagina_raw = str(entry.get('Página', '')).strip()

            # Skip if any required field is empty
            required_fields = [n_consulta, organo, fecha, normativa, hechos, pregunta, respuesta, pagina_raw]
            if not all(field for field in required_fields):
                print(f"Skipping entry with missing fields: {n_consulta}")
                continue

            # Extract numeric page number
            page_match = re.search(r'\d+', pagina_raw)
            pagina = page_match.group(0) if page_match else pagina_raw

            # Build full text (same structure as n8n)
            full_text = '\n\n'.join([
                f"Descripción de hechos:\n{hechos}",
                f"Pregunta:\n{pregunta}",
                f"Respuesta:\n{respuesta}"
            ])

            # Split into chunks
            chunks = self.split_text(full_text)

            # Base metadata (without part info)
            base_metadata = {
                'nConsulta': n_consulta,
                'organo': organo,
                'fecha': fecha,
                'normativa': normativa,
                'pagina': pagina
            }

            # Create a result for each chunk
            for idx, chunk_text in enumerate(chunks):
                # Add part info if multiple chunks
                metadata = base_metadata.copy()
                if len(chunks) > 1:
                    metadata['parte'] = f"{idx + 1} de {len(chunks)}"

                # Generate numeric ID: concatenate nConsulta + chunk index
                # Convert nConsulta to int, multiply by 100 and add chunk index to ensure uniqueness
                try:
                    numeric_id = int(n_consulta) * 100 + (idx + 1)
                except ValueError:
                    # If nConsulta is not numeric, use hash-based approach
                    numeric_id = abs(hash(f"{n_consulta}_{idx + 1}")) % (10**9)

                results.append({
                    'id': numeric_id,
                    'text': chunk_text,
                    'metadata': metadata
                })

        return results

    def process_json_string(self, json_string: str) -> List[Dict[str, Any]]:
        """Process JSON string directly."""
        data = json.loads(json_string)
        if not isinstance(data, list):
            raise ValueError("JSON must contain an array of documents")
        return self.process_entries(data)