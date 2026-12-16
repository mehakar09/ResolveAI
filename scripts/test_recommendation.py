import json
from backend.app.services.recommendation_service import (
    generate_recommendation
)

result = generate_recommendation(ticket_id=1)

print(json.dumps(result, indent=4, default=str))