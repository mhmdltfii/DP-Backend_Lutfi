from marshmallow import (
    Schema,
    fields,
    validate,
    validates,
    ValidationError,
    EXCLUDE
)


class UserRegisterSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    nama_lengkap = fields.Str(
        required=False,
        validate=validate.Length(
            min=3,
            max=100,
            error="Nama lengkap harus antara 3 hingga 100 karakter."
        )
    )

    username = fields.Str(
        required=True,
        validate=[
            validate.Length(
                min=4,
                max=30,
                error="Username harus antara 4 hingga 30 karakter."
            ),
            validate.Regexp(
                r'^[a-zA-Z0-9_]+$',
                error="Username hanya boleh berisi huruf, angka, dan underscore."
            )
        ],
        error_messages={
            "required": "Field username wajib diisi."
        }
    )

    email = fields.Email(
        required=True,
        error_messages={
            "required": "Field email wajib diisi.",
            "invalid": "Format alamat email tidak valid."
        }
    )

    password = fields.Str(
        required=True,
        load_only=True,
        validate=validate.Length(
            min=6,
            error="Password minimal harus 6 karakter."
        ),
        error_messages={
            "required": "Field password wajib diisi."
        }
    )

    role = fields.Str(
        load_default="user",
        validate=validate.OneOf(
            ["user", "admin"],
            error="Role hanya diperbolehkan 'user' atau 'admin'."
        )
    )

    @validates("username")
    def validate_reserved_username(self, value, **kwargs):
        reserved = {"admin", "root", "superuser", "system"}
        if value.lower() in reserved:
            raise ValidationError(
                f"Username '{value}' dilindungi sistem dan tidak dapat digunakan."
            )


class UserLoginSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    username = fields.Str(
        required=True,
        error_messages={"required": "Username wajib diisi."}
    )

    password = fields.Str(
        required=True,
        load_only=True,
        error_messages={"required": "Password wajib diisi."}
    )