import json

def read_json_config(spreadsheet, gid, config_col="config"):
    ws = spreadsheet.get_worksheet_by_id(int(gid))
    all_values = ws.get_all_values()
    header = all_values[0]
    rows = all_values[2:]
    try:
        col_index = header.index(config_col)
    except ValueError:
        raise ValueError(f"Cột '{config_col}' không tồn tại trong sheet")

    json_list = []
    for row_idx, row in enumerate(rows, start=3):
        if len(row) > col_index and row[col_index].strip():
            try:
                json_list.append(json.loads(row[col_index]))
            except json.JSONDecodeError as e:
                print(f"Error parsing JSON in row {row_idx}: {e}")
    return json_list
