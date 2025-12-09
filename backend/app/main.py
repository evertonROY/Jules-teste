from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.models import SearchRequest, SearchResult, Precedent
from app.services.engine import engine

app = FastAPI(title="Precedentes Qualificados MVP", version="0.1.0")

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    engine.load_data()
    engine.build_index()

class DraftRequest(BaseModel):
    precedent_id: str
    case_text: str

class DraftResponse(BaseModel):
    draft_text: str

@app.post("/api/search", response_model=list[SearchResult])
async def search_precedents(request: SearchRequest):
    try:
        results = engine.search(request.case_text, k=request.limit)
        response = []
        for precedent, score in results:
            # Simple mock explanation generation
            explanation = f"O caso apresenta alta similaridade ({score:.2%}) com o {precedent.tema} ({precedent.tribunal}), pois envolve fatos relacionados à tese: {precedent.tese[:100]}..."

            response.append(SearchResult(
                precedent=precedent,
                similarity=score,
                explanation=explanation
            ))
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate_draft", response_model=DraftResponse)
async def generate_draft(request: DraftRequest):
    # Find the precedent
    precedent = next((p for p in engine.precedents if p.id == request.precedent_id), None)
    if not precedent:
        raise HTTPException(status_code=404, detail="Precedent not found")

    draft = f"""
EXCELENTÍSSIMO SENHOR DOUTOR JUIZ DE DIREITO DA ___ VARA CÍVEL DA COMARCA DE ...

PROCESSO Nº ...

[NOME DO AUTOR], já qualificado nos autos, vem, respeitosamente, perante Vossa Excelência, apresentar

MANIFESTAÇÃO SOBRE PRECEDENTE QUALIFICADO

O caso em tela versa sobre [RESUMO DO CASO: {request.case_text}].

Cumpre destacar que a matéria já foi pacificada pelo Egrégio {precedent.tribunal}, no julgamento do {precedent.tema}, firmando a seguinte tese vinculante:

"{precedent.tese}"

Conforme se observa, o presente caso se amolda perfeitamente à hipótese tratada no precedente qualificado, uma vez que [EXPLICAÇÃO DA SIMILARIDADE].

Diante do exposto, requer a aplicação imediata do entendimento consolidado, garantindo-se a segurança jurídica e a isonomia, conforme determina o art. 927 do CPC.

Termos em que,
Pede deferimento.

[LOCAL], [DATA]
[ADVOGADO]
OAB/...
"""
    return DraftResponse(draft_text=draft)

@app.post("/api/generate_distinction", response_model=DraftResponse)
async def generate_distinction(request: DraftRequest):
    # Find the precedent
    precedent = next((p for p in engine.precedents if p.id == request.precedent_id), None)
    if not precedent:
        raise HTTPException(status_code=404, detail="Precedent not found")

    draft = f"""
EXCELENTÍSSIMO SENHOR DOUTOR JUIZ DE DIREITO DA ___ VARA CÍVEL DA COMARCA DE ...

PROCESSO Nº ...

[NOME DO AUTOR], já qualificado nos autos, vem, respeitosamente, perante Vossa Excelência, apresentar

MANIFESTAÇÃO DE DISTINÇÃO (DISTINGUISHING)

O caso em tela versa sobre [RESUMO DO CASO: {request.case_text}].

Embora a parte contrária invoque o precedente {precedent.tema} do {precedent.tribunal}, cumpre destacar que este NÃO SE APLICA ao caso concreto.

A tese firmada no {precedent.tema} é a seguinte:
"{precedent.tese}"

Ocorre que, no presente caso, há uma distinção fática fundamental:
[EXPLICAÇÃO DA DIFERENÇA FÁTICA].

Portanto, demonstrado o distinguishing, requer seja afastada a aplicação do referido precedente, devendo o caso ser julgado conforme as suas particularidades.

Termos em que,
Pede deferimento.

[LOCAL], [DATA]
[ADVOGADO]
OAB/...
"""
    return DraftResponse(draft_text=draft)

@app.get("/health")
async def health_check():
    return {"status": "ok"}
