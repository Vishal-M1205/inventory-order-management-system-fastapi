from app.models.roles import RoleEnum

SCOPES = {
    RoleEnum.ADMIN: [
        # user management
        "user:read:self",
        "user:read:any",
        "user:create:employee",
        "user:create:manager",
        "user:create:customer",
        "user:update:any",
        "user:delete:any",
        # profile
        "profile:read:self",
        "profile:update:self",
        "profile:read:any",
        "profile:update:any",
        "category:read",
        "category:create",
        "category:update",
        "product:read",
        "product:create",
        "product:update",
    ],
    RoleEnum.MANAGER: [
        "user:read:self",
        "user:create:employee",
        "user:create:customer",
        # profile: self only
        "profile:read:self",
        "profile:update:self",
        "category:read",
        "category:create",
        "category:update",
        "product:read",
        "product:create",
        "product:update",
    ],
    RoleEnum.EMPLOYEE: [
        "user:read:self",
        "profile:read:self",
        "profile:update:self",
        "category:read",
        "product:read",
    ],
    RoleEnum.CUSTOMER: [
        "user:read:self",
        "profile:read:self",
        "profile:update:self",
        "category:read",
        "product:read",
    ],
}
