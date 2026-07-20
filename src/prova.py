"""
Fase 2: Esplorazione del modello e del vocabolario.

Importa la classe Small_LLM_Model dal pacchetto llm_sdk.
Gioca con encode() per vedere come una frase viene trasformata in Token IDs.
Usa get_path_to_vocab_file() per caricare il vocabolario JSON.
Scrivi una funzione che esplora il vocabolario per capire a quale frammento
di testo corrisponde ogni numero.
"""

import json

from llm_sdk import Small_LLM_Model


def esplora_vocabolario(
    vocabolario: dict[str, int], token_id: int
) -> str:
    """Cerca a quale frammento di testo corrisponde un dato token ID."""
    for frammento, tid in vocabolario.items():
        if tid == token_id:
            return str(frammento)
    return f"<ID {token_id} non trovato>"


def main() -> None:
    # 1. Carica il modello
    model = Small_LLM_Model()

    # 2. Codifica una frase in Token IDs
    frase = "Ciao mondo"
    token_ids = model.encode(frase)
    print(f"Frase originale: {frase!r}")
    print(f"Token IDs:       {token_ids.tolist()[0]}")

    # 3. Carica il file del vocabolario
    vocab_path = model.get_path_to_vocab_file()
    print(f"\nVocabolario salvato in: {vocab_path}")

    with open(vocab_path, "r", encoding="utf-8") as f:
        vocab = json.load(f)

    # 4. Esplora il vocabolario: mappa ogni token ID al suo frammento di testo
    print("\nMappatura dei token della frase 'Ciao mondo':")
    for tid in token_ids.tolist()[0]:
        frammento = esplora_vocabolario(vocab, tid)
        print(f"  Token ID {tid:>6} -> {frammento!r}")

    # 5. Statistiche sul vocabolario
    print(f"\nIl vocabolario contiene {len(vocab)} entry.")
    print("Primi 5 elementi del vocabolario (testo -> ID):")
    for i, (k, v) in enumerate(list(vocab.items())[:5]):
        print(f"  {k!r} -> {v}")


if __name__ == "__main__":
    main()
