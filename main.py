from fastapi import FastAPI , Depends, HTTPException
from auth import require_admin ,require_student ,create_access_token
from auth_router import router as auth_router
from admin_router import router as admin_router


app = FastAPI()

app.include_router(auth_router)
app.include_router(admin_router)

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.get("/admin/test")
async def admin_test(current_user : dict = Depends(require_admin))->dict:
       return{"message": "admin access granted",
              "user_id": current_user.get("sub"),
              "role":current_user.get("role")}

@app.get("/portal/test")
async def student_test(current_user : dict = Depends(require_student))->dict:
       return{"message": "student access granted",
              "user_id": current_user.get("sub"),
              "role":current_user.get("role")}


