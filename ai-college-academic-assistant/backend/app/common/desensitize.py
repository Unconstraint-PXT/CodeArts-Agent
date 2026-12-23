import re


def desensitize_id_card(id_card: str | None) -> str | None:
    if not id_card or len(id_card) < 10:
        return id_card
    return id_card[:4] + "*" * (len(id_card) - 8) + id_card[-4:]


def desensitize_student_no(student_no: str | None) -> str | None:
    if not student_no:
        return student_no
    if len(student_no) <= 4:
        return student_no
    return student_no[:2] + "*" * (len(student_no) - 4) + student_no[-2:]


def desensitize_name(name: str | None) -> str | None:
    if not name:
        return name
    if len(name) <= 1:
        return name
    return name[0] + "*" * (len(name) - 1)


def desensitize_phone(phone: str | None) -> str | None:
    if not phone or len(phone) < 7:
        return phone
    return phone[:3] + "*" * (len(phone) - 7) + phone[-4:]