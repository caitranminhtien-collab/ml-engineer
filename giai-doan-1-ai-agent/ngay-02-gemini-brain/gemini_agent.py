import os
import json
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

class AgentDecission(BaseModel):
    thought: str = Field(description="suy luan tung buoc ve viec can lam tiep theo")
    action: Optional[str] = Field(default=None, description="ten cong cu can goi hoac null neu da co cau tra loi cuoi ")
    action_input: Optional[str] = Field(default=None, description="dau vao cong cu hoac null neu da co cau tra loi cuoi")
    final_answer: Optional[str] = Field(default=None, description="cau tra loi cuoi cho nguoi dung hoac null neu can cong cu")
load_dotenv()
client = genai.Client()

def gia_tra_san_pham(ten_sp: str) -> str:
    kho_gia ={
        "ao khoac": "450000",
        "quan jean": "350000",
        "giay sneaker": "800000",
    }
    return kho_gia.get(ten_sp.lower(),"khong tim thay san pham")
def tinh_tien_sau_giam_gia(gia_va_phan_tram: str) -> str:
    try:
        gia_str, phan_tram_str = gia_va_phan_tram.split(",")
        gia = float(gia_str.strip())
        giam = float(phan_tram_str.strip())
        if gia < 0:
            return "Loi: Gia goc khong duoc am."
        if giam < 0 or giam > 100:
            return "Loi: Phan tram giam phai nam trong khoang 0-100."
        ket_qua = gia * (1 - giam / 100)
        return str(int(ket_qua))
    except ValueError:
        return (
            "Loi dinh dang: Vui long truyen dung "
            "'gia_goc,phan_tram_giam', vi du: '350000,20'"
        )
TOOLS = {
    "tra_gia_san_pham" : gia_tra_san_pham,
    "tinh_tien_sau_giam_gia": tinh_tien_sau_giam_gia,
}

def gemini_brain(memory: list) -> dict:
    system_prompt = f"""
    Ban la mot AI Agent tu van ban hang hoat dong theo vong lap react (thought -> action -> observation)
    danh sach cac tool hien co: {list(TOOLS.keys())}
    - tra_gia_san_pham: truyen vao ten san pham
    - tinh_tien_sau_giam_gia: truyen vao chuoi "gia_goc,phan_tram_giam"
    Quy tac:
    1. neu chua du thong tin goi 1 cong cu phu hop
    2. chi duoc goi action nam trong danh sach
    3. Khi da co du du lieu tu observation de tra loi dien vao final_answer va de action = null va action_input = null
    4. Neu Observation thong bao khong tim thay san pham,khong duoc tu tao gia san pham.
    5. Neu khong tim thay san pham, hay tra loi nguoi dung rang san pham hien khong co trong kho va ket thuc."""
    history_text = "\n".join(memory)
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=history_text,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                response_schema=AgentDecission,
                temperature=0.1,
            ),
        )
        decision = AgentDecission.model_validate_json(response.text)
        return decision.model_dump()
    except Exception as error:
        print(f"[API ERROR]: {error}")
        return {
            "thought": "Gemini API dang gap su co.",
            "action": None,
            "action_input": None,
            "final_answer": (
            "Xin loi, he thong dang gap su co khi xu ly yeu cau. "
            "Vui long thu lai sau."
            )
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
        decision = gemini_brain(memory)
        print(f"[suy nghi]: {decision['thought']}")
        if decision.get("final_answer"):
            print(f"[ket qua]: {decision['final_answer']}")
            break
        action = decision['action']
        action_input = decision['action_input']
        print(f"[hanh dong]: {action} voi input: {action_input}")
        if action in TOOLS:
            tool_function = TOOLS[action]
            observation = tool_function(action_input)
        else:
            observation = f"khong co tool phu hop voi hanh dong: {action} Hay chon mot trong cac tool sau: {list(TOOLS.keys())}"
        print(f"[quan sat]: {observation}\n")
        memory.append(f"thought: {decision['thought']}")
        memory.append(f"Action: {action}({action_input})")
        memory.append(f"Observation: {observation}")
if __name__ == "__main__":
    run_agent(
        "Toi muon mua mot chiec tui xach, "
        "hay cho toi biet gia va tinh tien sau khi giam 20%."
    )