def read_enum_map(spreadsheet, gid):
    ws = spreadsheet.get_worksheet_by_id(int(gid))
    all_values = ws.get_all_values()
    header = all_values[0]
    rows = all_values[2:]
    enum_map = {}
    for col_index, enum_name in enumerate(header):
        enum_name = enum_name.strip()
        if not enum_name:
            continue
        values = [row[col_index].strip() for row in rows if len(row) > col_index and row[col_index].strip()]
        if values:
            enum_map[enum_name] = values
    return enum_map
