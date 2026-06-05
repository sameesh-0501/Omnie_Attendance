from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import (
    get_swagger_ui_html,
    get_swagger_ui_oauth2_redirect_html,
)
from fastapi.responses import HTMLResponse

from api.routes import router
from core.config import config

settings = config()

@router.get("/")
def health_check():
    return {"Greeting": "Welcome to Employee Attendance Portal API"}

swagger_ui_init_oauth = None
if (
    settings.is_microsoft_auth_enabled
    and settings.azure_swagger_client_id_url
    and settings.azure_authorization_url
):
    swagger_ui_init_oauth = {
        "clientId": settings.azure_swagger_client_id_url,
        "usePkceWithAuthorizationCodeGrant": True,
        "scopes": settings.azure_scope_url,
    }

if settings.is_microsoft_auth_enabled:
    app = FastAPI(
        title=settings.app_name,
        docs_url=None,
        redoc_url=None,
        swagger_ui_init_oauth=swagger_ui_init_oauth,
    )
else:
    app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

if settings.is_microsoft_auth_enabled:

    @app.get("/docs", include_in_schema=False)
    def custom_swagger_ui_html() -> HTMLResponse:
        return get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title=f"{settings.app_name} - Swagger UI",
            swagger_ui_parameters={
                "oauth2RedirectUrl": (
                    f"http://localhost:{settings.api_port}/ui/ms/authcode"
                ),
            },
            init_oauth=swagger_ui_init_oauth,
        )


    @app.get("/ui/ms/authcode", include_in_schema=False)
    def swagger_ui_redirect() -> HTMLResponse:
        return get_swagger_ui_oauth2_redirect_html()
