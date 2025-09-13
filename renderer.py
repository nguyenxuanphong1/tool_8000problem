import random

# -----------------------------
# 🔧 Fake generator
# -----------------------------
def generate_fake_answers(correct, count=3, enum=None, is_number=False):
    fakes = set()
    while len(fakes) < count:
        if is_number:
            fake = str(random.randint(max(1, int(correct)-5), int(correct)+5))
        else:
            if enum:
                fake = ",".join(random.choice(enum) for _ in range(len(correct.split(","))))
            else:
                fake = ",".join(random.choice(["+","-","x",":"]) for _ in range(len(correct.split(","))))
        if fake != correct:
            fakes.add(fake)
    return list(fakes)


# -----------------------------
# 🎨 Render operation with options
# -----------------------------
def render_operation_with_options(config, enum_map, saved_values=None):
    n = random.randint(config.get("numberCount", {}).get("min", 3),
                       config.get("numberCount", {}).get("max", 5))
    min_val = config.get("numberConfig", {}).get("min", 1)
    max_val = config.get("numberConfig", {}).get("max", 10)
    numbers = [random.randint(min_val, max_val) for _ in range(n)]

    operators = ["+", "-", "x", ":"]
    if config.get("operationConfig", {}).get("get") == "randomFromEnum":
        enum_name = config["operationConfig"]["parameter"].get("enum")
        operators = enum_map.get(enum_name, ["+", "-", "x", ":"])

    expr = [str(numbers[0])]
    current_total = numbers[0]
    ops_used = []

    for i in range(1, n):
        op = random.choice(operators)
        ops_used.append(op)
        if op == "+":
            current_total += numbers[i]
        elif op == "-":
            current_total -= numbers[i]
        elif op == "x":
            current_total *= numbers[i]
        elif op == ":":
            if numbers[i] != 0:
                current_total = int(current_total / numbers[i])
        expr.append("_" if config.get("mathSymbol") else op)
        expr.append(str(numbers[i]))

    # isParameter case
    if config.get("isParameter"):
        replace_index = random.randint(0, len(numbers) - 1)
        correct_value = numbers[replace_index]
        parameter_symbol = "X"
        if saved_values:
            parameter_symbol = saved_values[0]

        expr_parts = []
        for i, num in enumerate(numbers):
            if i > 0:
                expr_parts.append(ops_used[i-1])
            expr_parts.append(str(parameter_symbol) if i==replace_index else str(num))
        question_text = " ".join(expr_parts) + f" = {current_total}"

        answer_correct = str(correct_value)
        fake_answers = generate_fake_answers(answer_correct, 3, is_number=True)
        all_answers = [answer_correct] + fake_answers
        random.shuffle(all_answers)

        option_ids = ["a","b","c","d"]
        all_options = [{"id": option_ids[i], "type":"Text","Data":val} for i,val in enumerate(all_answers)]
        answer_id = next(opt["id"] for opt in all_options if opt["Data"]==answer_correct)
        return question_text, all_options, answer_id

    # mathSymbol case
    question_text = " ".join(expr) + f" = {current_total}"
    if config.get("mathSymbol"):
        answer_correct = ",".join(ops_used)
        fake_answers = generate_fake_answers(answer_correct, 3, enum=operators, is_number=False)
        all_answers = [answer_correct] + fake_answers
        random.shuffle(all_answers)
        option_ids = ["a","b","c","d"]
        all_options = [{"id": option_ids[i], "type":"Text","Data":val} for i,val in enumerate(all_answers)]
        answer_id = next(opt["id"] for opt in all_options if opt["Data"]==answer_correct)
        return question_text, all_options, answer_id
    else:
        return question_text, [], ""


# -----------------------------
# 🎨 Render operation with grouping (isgrouping)
# -----------------------------
def render_operation_with_grouping(config, enum_map, saved_values=None):
    n = random.randint(config.get("numberCount", {}).get("min", 2),
                       config.get("numberCount", {}).get("max", 6))
    min_val = config.get("numberConfig", {}).get("min", 1)
    max_val = config.get("numberConfig", {}).get("max", 10)
    numbers = [random.randint(min_val, max_val) for _ in range(n)]

    operators = enum_map.get(config.get("operationConfig", {}).get("parameter", {}).get("enum"), ["+","-"])
    parameter_symbol = saved_values[0] if saved_values else "X"

    expr_parts = [f"({parameter_symbol} {random.choice(operators)} {num})" for num in numbers]
    expr_text = " + ".join(expr_parts)

    try:
        result_val = eval(expr_text.replace(parameter_symbol,"1"))
    except:
        result_val = 0

    answer_correct = "Số chẵn" if result_val%2==0 else "Số lẻ"
    all_options = [{"id":"odd","type":"Text","Data":"Số lẻ"},
                   {"id":"even","type":"Text","Data":"Số chẵn"}]
    answer_id = "even" if result_val%2==0 else "odd"
    return expr_text, all_options, answer_id


# -----------------------------
# 🎨 Render arrayOperation
# -----------------------------
def render_array_operation(config, enum_map):
    n = random.randint(config.get("numberCount", {}).get("min",2),
                       config.get("numberCount", {}).get("max",4))
    min_val = config.get("numberConfig", {}).get("min",1)
    max_val = config.get("numberConfig", {}).get("max",10)
    not_repeat = config.get("notRepeatNumber", False)

    numbers = []
    while len(numbers)<n:
        val = random.randint(min_val,max_val)
        if not_repeat and val in numbers:
            continue
        numbers.append(val)

    operators = ["+","-"]
    if config.get("operationConfig", {}).get("get")=="randomFromEnum":
        enum_name = config["operationConfig"]["parameter"].get("enum")
        operators = enum_map.get(enum_name, ["+","-"])

    expr_parts = [str(numbers[0])]
    total = numbers[0]
    for i in range(1,n):
        op = random.choice(operators)
        expr_parts.append(op)
        expr_parts.append(str(numbers[i]))
        total = total + numbers[i] if op=="+" else total - numbers[i]
    return " ".join(expr_parts), total


# -----------------------------
# 🎨 Render arrayList
# -----------------------------
def render_array_list(config, enum_map):
    count = random.randint(config.get("numberCount", {}).get("min",4),
                           config.get("numberCount", {}).get("max",6))
    # CASE 1: numberStep → cấp số cộng
    if "numberStep" in config:
        step_min = config["numberStep"].get("min",1)
        step_max = config["numberStep"].get("max",5)
        step = random.randint(step_min, step_max)
        start = random.randint(config.get("numberConfig", {}).get("min",1),
                               config.get("numberConfig", {}).get("max",10))
        sequence = [start + i*step for i in range(count)]
        answer_correct = str(sequence[-1] + step)

        fake_answers = generate_fake_answers(answer_correct,3,is_number=True)
        all_answers = [answer_correct]+fake_answers
        random.shuffle(all_answers)
        option_ids = ["a","b","c","d"]
        all_options = [{"id":option_ids[i],"type":"Text","Data":val} for i,val in enumerate(all_answers)]
        answer_id = next(opt["id"] for opt in all_options if opt["Data"]==answer_correct)
        return ", ".join(map(str,sequence)), all_options, answer_id

    # CASE 2: accelerometer → tăng dần step
    if "accelerometer" in config:
        step_min = config["accelerometer"].get("min",1)
        step_max = config["accelerometer"].get("max",5)
        step = random.randint(step_min, step_max)
        start = random.randint(config.get("numberConfig", {}).get("min",1),
                               config.get("numberConfig", {}).get("max",10))
        sequence = [start]
        for i in range(1,count):
            sequence.append(sequence[-1]+step)
        answer_correct = str(sequence[-1]+step)
        fake_answers = generate_fake_answers(answer_correct,3,is_number=True)
        all_answers = [answer_correct]+fake_answers
        random.shuffle(all_answers)
        option_ids = ["a","b","c","d"]
        all_options = [{"id":option_ids[i],"type":"Text","Data":val} for i,val in enumerate(all_answers)]
        answer_id = next(opt["id"] for opt in all_options if opt["Data"]==answer_correct)
        return ", ".join(map(str,sequence)), all_options, answer_id

    # CASE 3: logic cũ arrayOperation → đếm số 2 chữ số
    op_cfg = config.get("operationList", {})
    expressions, results = [], []
    for _ in range(count):
        expr, val = render_array_operation(op_cfg, enum_map)
        expressions.append(expr)
        results.append(val)
    answer_correct = str(sum(10<=v<=99 for v in results))
    fake_answers = generate_fake_answers(answer_correct,3,is_number=True)
    all_answers = [answer_correct]+fake_answers
    random.shuffle(all_answers)
    option_ids = ["a","b","c","d"]
    all_options = [{"id":option_ids[i],"type":"Text","Data":val} for i,val in enumerate(all_answers)]
    answer_id = next(opt["id"] for opt in all_options if opt["Data"]==answer_correct)
    return ", ".join(expressions), all_options, answer_id


# -----------------------------
# 🎨 Render single question
# -----------------------------
def render_single_question_with_options(json_item, enum_map):
    text_parts = []
    saved_values = []
    all_options = []
    answer_id = ""

    for sub in json_item:
        if not isinstance(sub, dict):
            continue
        t = sub.get("type")
        g = sub.get("get")
        p = sub.get("parameter", {})

        if t=="string":
            if g=="static":
                val = p.get("value","")
            elif g=="randomFromEnum":
                enum_name = p.get("enum")
                val = random.choice(enum_map.get(enum_name,["?"]))
            elif g=="copyFrom":
                idx = p.get("index",0)
                val = saved_values[idx] if 0<=idx<len(saved_values) else "?"
            text_parts.append(val)
            saved_values.append(val)

        elif t=="operationList":
            if p.get("isgrouping"):
                text, opts, ans = render_operation_with_grouping(p, enum_map, saved_values)
            else:
                text, opts, ans = render_operation_with_options(p, enum_map, saved_values)
            text_parts.append(text)
            if opts:
                all_options = opts
                answer_id = ans

        elif t=="arrayList":
            text, opts, ans = render_array_list(p, enum_map)
            text_parts.append(text)
            if opts:
                all_options = opts
                answer_id = ans

    return "".join(text_parts), all_options, answer_id


# -----------------------------
# 🎨 Render list of questions
# -----------------------------
def render_questions_list(json_list, enum_map):
    results_text = []
    all_options_list = []
    answer_id_list = []

    for item in json_list:
        # Nếu item là list con (một câu hỏi)
        if isinstance(item, list):
            text, opts, ans = render_single_question_with_options(item, enum_map)
            results_text.append(text)
            all_options_list.append(opts)
            answer_id_list.append(ans)
    return results_text, all_options_list, answer_id_list 
