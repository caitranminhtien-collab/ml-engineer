def gia_tra_san_pham(ten_sp: str) -> str:
    kho_gia ={
        "ao khoac": "450000",
        "quan jean": "350000",
        "giay sneaker": "800000",
    }
    return kho_gia.get(ten_sp.lower(),"khong tim thay san pham")
def tinh_tien_sau_giam_gia(gia_va_phan_tram: str) -> str:
    gia_str, phan_tram_str = gia_va_phan_tram.split(",")
    gia = float(gia_str)
    giam = float(phan_tram_str)
    ket_qua = gia * (1- giam/100)
    return str(int(ket_qua))
TOOLS = {
    "tra_gia_san_pham" : gia_tra_san_pham,
    "tinh_tien_sau_giam_gia": tinh_tien_sau_giam_gia,
}
def mock_llm_brain(memory: list) -> list:
    if len(memory) == 1:
        return{
            "thought" : "toi da thu nghiem goi tool khong ton tai",
            "action" : "tra_gia_san_pham",
            "action_input" : "ao khoac"
        }
    elif len(memory) == 3:
        return{
            "thought" : "gia goc la 450000. Bay gio se tinh sau khi giam 20%",
            "action" : "tinh_tien_sau_giam_gia",
            "action_input" : "450000,20"
        }
    else:
        return{
            "thought" : "toi da co du thong tin tra loi",
            "action" : "final_answer",
            "output" : "gia sau khi giam 20% la 360000"
        }
def run_agent(user_query: str, max_steps: int = 5):
    memory = [f"User: {user_query}"]
    step = 0
    print(f"dang bat dau xu ly: {user_query}\n")
    while True:
        step += 1
        if step > max_steps:
            print("da vuot qua so buoc toi da")
            break
        decision = mock_llm_brain(memory)
        print(f"[suy nghi]: {decision['thought']}")
        action = decision['action']
        if action == "final_answer":
            print(f"[ket qua]: {decision['output']}")
            break
        action_input = decision['action_input']
        print(f"[hanh dong]: {action} voi input: {action_input}")
        if action in TOOLS:
            tool_function = TOOLS[action]
            observation = tool_function(action_input)
        else:
            observation = f"khong co tool phu hop voi hanh dong: {action}"
        print(f"[quan sat]: {observation}\n")
        memory.append(f"Action: {action}({action_input})")
        memory.append(f"Observation: {observation}")
if __name__ == "__main__":
    run_agent("gia ao khoac sau khi giam 20%")