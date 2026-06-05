"""Employee Manager Mapping service layer."""

from domain.employee_manager_mapping.service import (
    create_mapping,
    delete_mapping,
    get_active_mapping,
    get_by_id,
    list_mappings,
    update_mapping,
)


def create_new_mapping(db, data):
    return create_mapping(db, data.model_dump())


def get_mapping(db, mapping_id: int):
    return get_by_id(db, mapping_id)


def get_employee_manager(db, employee_id: int):
    return get_active_mapping(db, employee_id)


def get_all_mappings(db):
    return list_mappings(db)


def update_existing_mapping(db, mapping_id: int, update_data):
    return update_mapping(
        db,
        mapping_id,
        update_data.model_dump(exclude_unset=True),
    )


def delete_existing_mapping(db, mapping_id: int):
    return delete_mapping(db, mapping_id)