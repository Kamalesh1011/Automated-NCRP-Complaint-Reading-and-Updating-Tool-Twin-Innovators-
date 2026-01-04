import json
from utils.json_loader import load_json
from agents.orchestration_agent import orchestrate
from utils.excel_writer import write_excel
from pathlib import Path

INPUT_JSON = "data/input/output_ncrp_data.json"
JSON_OUTPUT = "data/output/enriched_complaint.json"
EXCEL_OUTPUT = "data/output/enriched_complaints.xlsx"

def main():
    complaint = load_json(INPUT_JSON)
    enriched = orchestrate(complaint)

    Path(JSON_OUTPUT).parent.mkdir(parents=True, exist_ok=True)

    with open(JSON_OUTPUT, "w", encoding="utf-8") as f:
        json.dump(enriched, f, indent=2)

    write_excel(enriched, EXCEL_OUTPUT)

    # ✅ PRINT MEMBER 2 OUTPUT IN TERMINAL
    print("\n===== MEMBER 2 AGENT OUTPUT =====")
    print(json.dumps(enriched["member2_outputs"], indent=2))
    print("================================\n")

    print("✅ Member 2 processing completed successfully")

if __name__ == "__main__":
    main()
