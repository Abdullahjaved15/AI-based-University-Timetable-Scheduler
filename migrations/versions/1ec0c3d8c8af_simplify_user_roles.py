"""Simplify user roles to ADMIN and VIEWER"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "1ec0c3d8c8af"
down_revision = "14b38276ae6a"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    dialect = bind.dialect.name

    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(sa.Column("role_new", sa.String(length=20), nullable=True))

    op.execute(
        """
        UPDATE users
        SET role_new = CASE
            WHEN role IN ('SUPER_ADMIN', 'DEPARTMENT_ADMIN') THEN 'ADMIN'
            ELSE 'VIEWER'
        END
        """
    )

    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_column("role")
        batch_op.alter_column(
            "role_new",
            new_column_name="role",
            existing_type=sa.String(length=20),
            nullable=False,
        )
        batch_op.create_check_constraint(
            "ck_users_role", "role IN ('ADMIN','VIEWER')"
        )

    if dialect == "postgresql":
        op.execute("DROP TYPE IF EXISTS role_enum")


def downgrade():
    role_enum = sa.Enum(
        "SUPER_ADMIN", "DEPARTMENT_ADMIN", "VIEWER", name="role_enum"
    )
    bind = op.get_bind()
    role_enum.create(bind, checkfirst=True)

    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_constraint("ck_users_role", type_="check")
        batch_op.add_column(sa.Column("role_old", role_enum, nullable=True))

    op.execute(
        """
        UPDATE users
        SET role_old = CASE
            WHEN role = 'ADMIN' THEN 'SUPER_ADMIN'
            ELSE 'VIEWER'
        END
        """
    )

    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_column("role")
        batch_op.alter_column(
            "role_old",
            new_column_name="role",
            existing_type=role_enum,
            nullable=False,
        )

