from flask import Blueprint, jsonify, g

from app.core.web.decorators import validate_json
from .import_service import ImportService 

bp = Blueprint("imports", __name__)


@bp.route("/imports", methods=('POST',))
@validate_json('citizens', list)
def handle_import(import_service: ImportService):
    payload = g.payload

    import_id = import_service.import_citizens(payload.get('citizens'))

    return jsonify({'data': {'import_id': import_id}}), 201
