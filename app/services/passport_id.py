def generate_luxpass_id(passport_db_id: int, year: int) -> str:
    return f"LP-{year}-{passport_db_id:04d}"