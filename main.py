import json
from gspread import Cell
from sheet_utils import connect_sheet
from enum_utils import read_enum_map
from json_utils import read_json_config
from renderer import render_single_question_with_options

if __name__ == "__main__":
    sheet_id = "1InrsBKLeVV8nZ4V3QtTCRru4I3nQOrdEtTr-2Y3jh3Q"
    gid_enum = "129148297"
    gid_json = "1859833966"
    gid_output = "650609190"
    creds_file = "./service_account.json"

    spreadsheet = connect_sheet(creds_file, sheet_id)
    ENUM_MAP = read_enum_map(spreadsheet, gid_enum)
    json_data_from_sheet = read_json_config(spreadsheet, gid_json)
    ws_output = spreadsheet.get_worksheet_by_id(int(gid_output))

    header = ws_output.get_all_values()[0]
    idx_id = header.index("problemTemplateId")
    idx_text = header.index("text")
    idx_options = header.index("options")
    idx_answer = header.index("answer")

    all_values = ws_output.get_all_values()
    empty_row = next((i for i, r in enumerate(all_values[2:], start=3)
                      if not r[idx_id].strip() and not r[idx_text].strip()), len(all_values)+1)

    ids_input = input("Nhập ID bài toán muốn render (ví dụ 1,7,9): ")
    try:
        selected_ids = [int(x.strip())-1 for x in ids_input.split(",") if x.strip().isdigit()]
    except ValueError:
        print("Nhập không hợp lệ!")
        exit(1)
    selected_ids = [i for i in selected_ids if 0 <= i < len(json_data_from_sheet)]
    if not selected_ids:
        print("Không có ID hợp lệ!")
        exit(1)

    batch_cells = []
    current_row = empty_row

    for json_index in selected_ids:
        json_item = json_data_from_sheet[json_index]
        if isinstance(json_item, list) and len(json_item) > 0 and isinstance(json_item[0], list):
            for sub_item in json_item:
                text, options_json, answer_id = render_single_question_with_options(sub_item, ENUM_MAP)
                batch_cells.append(Cell(row=current_row, col=idx_id+1, value=json_index+1))
                batch_cells.append(Cell(row=current_row, col=idx_text+1, value=text))
                batch_cells.append(Cell(row=current_row, col=idx_options+1, value=json.dumps(options_json, ensure_ascii=False)))
                batch_cells.append(Cell(row=current_row, col=idx_answer+1, value=answer_id))
                current_row += 1
        else:
            text, options_json, answer_id = render_single_question_with_options(json_item, ENUM_MAP)
            batch_cells.append(Cell(row=current_row, col=idx_id+1, value=json_index+1))
            batch_cells.append(Cell(row=current_row, col=idx_text+1, value=text))
            batch_cells.append(Cell(row=current_row, col=idx_options+1, value=json.dumps(options_json, ensure_ascii=False)))
            batch_cells.append(Cell(row=current_row, col=idx_answer+1, value=answer_id))
            current_row += 1

    if batch_cells:
        ws_output.update_cells(batch_cells)
        print(f"🎉 Đã render {len(selected_ids)} ID với text, options và answer, mỗi bài 1 ô!")
