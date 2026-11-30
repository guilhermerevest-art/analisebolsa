"""Alertas pelo WhatsApp: número do usuário confirmado por código

Revision ID: 0006
Revises: 0005
Create Date: 2026-11-26
"""

from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None

UPGRADE = """
CREATE TABLE whatsapp_usuarios (
  user_id        TEXT PRIMARY KEY REFERENCES users ON DELETE CASCADE,
  numero         TEXT NOT NULL CHECK (numero ~ '^[0-9]{12,13}$'),
  confirmado_em  TIMESTAMPTZ,
  codigo_hash    TEXT,
  codigo_expira  TIMESTAMPTZ,
  tentativas     INT NOT NULL DEFAULT 0,
  codigo_enviado TIMESTAMPTZ,
  envios_hoje    INT NOT NULL DEFAULT 0,
  criado_em      TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""

DOWNGRADE = "DROP TABLE whatsapp_usuarios;"


def upgrade() -> None:
    op.execute(UPGRADE)


def downgrade() -> None:
    op.execute(DOWNGRADE)
