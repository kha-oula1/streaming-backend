
import datetime
import json
import logging
import os
import uuid

import azure.functions as func
import azure.durable_functions as df
from azure.cosmos import CosmosClient
from azure.cosmos.exceptions import CosmosHttpResponseError
from moderation import check_message

app = df.DFApp(http_auth_level=func.AuthLevel.ANONYMOUS)
logging.basicConfig(level=logging.INFO)

DATABASE_NAME = "streamingdb"


# --------------------------------------------------
# COSMOS DB CONNECTION
# --------------------------------------------------

def get_container(container_name: str):
    """Connect to a Cosmos DB container."""

    connection_string = os.getenv("COSMOS_CONNECTION_STRING")

    if not connection_string:
        logging.error("COSMOS_CONNECTION_STRING is missing")
        raise RuntimeError("Cosmos DB connection string is not configured")

    client = CosmosClient.from_connection_string(connection_string)

    database = client.get_database_client(DATABASE_NAME)

    return database.get_container_client(container_name)


def get_activity_container(container_name: str):
    """Connect to a stream-event container in the StreamData database."""
    connection_string = os.getenv("CosmosDBConnection")
    if not connection_string:
        logging.error("CosmosDBConnection is missing")
        raise RuntimeError("Cosmos DB connection string is not configured")

    client = CosmosClient.from_connection_string(connection_string)
    database = client.get_database_client("StreamData")
    return database.get_container_client(container_name)


def get_stream_id(event_data: dict) -> str:
    stream_id = event_data.get("stream_id")
    if not isinstance(stream_id, str) or not stream_id.strip():
        raise ValueError("A non-empty stream_id is required.")
    return stream_id.strip()


def json_response(data: dict, status_code: int = 200):
    """Return a JSON HTTP response."""

    return func.HttpResponse(
        json.dumps(data, ensure_ascii=False),
        status_code=status_code,
        mimetype="application/json"
    )


# --------------------------------------------------
# ROUTE 1: POST /api/message
# --------------------------------------------------

@app.route(
    route="message",
    methods=["POST"],
    auth_level=func.AuthLevel.ANONYMOUS
)
def message(req: func.HttpRequest) -> func.HttpResponse:
    """Moderate and store an incoming chat message."""

    try:
        body = req.get_json()
    except ValueError:
        return json_response(
            {"error": "Invalid JSON body."},
            400
        )

    if not isinstance(body, dict):
        return json_response(
            {"error": "Request body must be a JSON object."},
            400
        )

    content = body.get("content")
    username = body.get("username", "anonymous")

    if not isinstance(content, str) or not content.strip():
        return json_response(
            {"error": "A non-empty content field is required."},
            400
        )

    if not isinstance(username, str) or not username.strip():
        return json_response(
            {"error": "Username must be a non-empty string."},
            400
        )

    username = username.strip()

    logging.info("Received message from user: %s", username)

    # Step 1: AI moderation
    try:
        moderation_result = check_message(content.strip())

        logging.info(
            "Moderation result: %s",
            json.dumps(moderation_result)
        )

    except Exception:
        logging.exception("Moderation service failed")

        return json_response(
            {"error": "Moderation service failed."},
            500
        )

    if not isinstance(moderation_result, dict):
        return json_response(
            {"error": "Invalid moderation response."},
            500
        )

    if not isinstance(moderation_result.get("is_allowed"), bool):
        return json_response(
            {"error": "Invalid moderation decision."},
            500
        )

    created_message = {
        "id": str(uuid.uuid4()),
        "content": content.strip(),
        "username": username,
        "timestamp": datetime.datetime.now(
            datetime.timezone.utc
        ).isoformat()
    }

    # Step 2: Handle rejected messages
    if not moderation_result["is_allowed"]:

        violation = {
            **created_message,
            "category": moderation_result.get("category", "unknown"),
            "confidence": moderation_result.get("confidence", 0.0),
            "reason": moderation_result.get("reason", "")
        }

        try:
            container = get_container("violations")

            container.create_item(body=violation)

            logging.warning(
                "Violation saved successfully: id=%s category=%s",
                violation["id"],
                violation["category"]
            )

            return json_response({
                "message": "Message rejected by moderation.",
                "id": violation["id"],
                "category": violation["category"],
                "confidence": violation["confidence"],
                "reason": violation["reason"]
            }, 403)

        except CosmosHttpResponseError:
            logging.exception("Cosmos DB violation insertion failed")

            return json_response(
                {"error": "Failed to save violation in Cosmos DB."},
                500
            )

        except Exception:
            logging.exception("Violation storage error")

            return json_response(
                {"error": "Unexpected violation storage error."},
                500
            )

    # Step 3: Store allowed messages
    try:
        container = get_container("messages")

        container.create_item(body=created_message)

        logging.info(
            "Normal message saved: id=%s",
            created_message["id"]
        )

        return json_response(created_message, 200)

    except CosmosHttpResponseError:
        logging.exception("Cosmos DB message insertion failed")

        return json_response(
            {"error": "Failed to save message in Cosmos DB."},
            500
        )

    except Exception:
        logging.exception("Message storage error")

        return json_response(
            {"error": "Unexpected message storage error."},
            500
        )


# --------------------------------------------------
# ROUTE 2: GET /api/messages
# --------------------------------------------------

@app.route(
    route="messages",
    methods=["GET"],
    auth_level=func.AuthLevel.ANONYMOUS
)
def messages(req: func.HttpRequest) -> func.HttpResponse:
    """Retrieve normal messages from Cosmos DB."""

    try:
        container = get_container("messages")

        items = list(
            container.read_all_items()
        )

        metadata_fields = {
            "_rid",
            "_self",
            "_etag",
            "_attachments",
            "_ts"
        }

        results = [
            {
                key: value
                for key, value in item.items()
                if key not in metadata_fields
            }
            for item in items
        ]

        return json_response({
            "messages": results,
            "count": len(results)
        })

    except CosmosHttpResponseError:
        logging.exception("Failed to retrieve messages")

        return json_response(
            {"error": "Cosmos DB retrieval failed."},
            500
        )

    except Exception:
        logging.exception("Unexpected messages retrieval error")

        return json_response(
            {"error": "Unexpected error retrieving messages."},
            500
        )


# --------------------------------------------------
# ROUTE 3: GET /api/health
# --------------------------------------------------

@app.route(
    route="health",
    methods=["GET"],
    auth_level=func.AuthLevel.ANONYMOUS
)
def health(req: func.HttpRequest) -> func.HttpResponse:
    """Check API availability."""

    return json_response({
        "status": "healthy",
        "service": "streaming-backend"
    })


# --------------------------------------------------
# ROUTE 4: GET /api/violations
# Optional query parameter: category
# --------------------------------------------------

@app.route(
    route="violations",
    methods=["GET"],
    auth_level=func.AuthLevel.ANONYMOUS
)
def get_violations(req: func.HttpRequest) -> func.HttpResponse:
    """Retrieve moderation violations with optional filtering."""

    category = req.params.get("category")

    allowed_categories = {
        "toxic",
        "spam",
        "harassment"
    }

    if category:
        category = category.strip().lower()

        if category not in allowed_categories:
            return json_response({
                "error": "Invalid category.",
                "allowed_categories": sorted(allowed_categories)
            }, 400)

    try:
        container = get_container("violations")

        query = "SELECT * FROM c"
        parameters = []

        if category:
            query += " WHERE LOWER(c.category) = @category"

            parameters.append({
                "name": "@category",
                "value": category
            })

        query += " ORDER BY c.timestamp DESC"

        items = list(
            container.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=True
            )
        )

        metadata_fields = {
            "_rid",
            "_self",
            "_etag",
            "_attachments",
            "_ts"
        }

        results = [
            {
                key: value
                for key, value in item.items()
                if key not in metadata_fields
            }
            for item in items
        ]

        logging.info(
            "Retrieved %d violations. Category=%s",
            len(results),
            category
        )

        return json_response({
            "violations": results,
            "category": category,
            "count": len(results)
        })

    except CosmosHttpResponseError:
        logging.exception("Cosmos DB violation retrieval failed")

        return json_response(
            {"error": "Failed to retrieve violations from Cosmos DB."},
            500
        )

    except Exception:
        logging.exception("Unexpected violations retrieval error")

        return json_response(
            {"error": "Unexpected error retrieving violations."},
            500
        )


@app.route(
    route="stats/{stream_id}",
    methods=["GET"],
    auth_level=func.AuthLevel.ANONYMOUS
)
def get_stream_stats(req: func.HttpRequest) -> func.HttpResponse:
    stream_id = req.route_params.get("stream_id")
    if not isinstance(stream_id, str) or not stream_id.strip():
        return json_response({"error": "A stream_id is required."}, 400)

    stream_id = stream_id.strip()
    try:
        container = get_activity_container("stats")
        items = list(container.query_items(
            query="SELECT TOP 1 * FROM c WHERE c.stream_id = @stream_id",
            parameters=[{"name": "@stream_id", "value": stream_id}],
            enable_cross_partition_query=True
        ))
        stats = items[0] if items else {}

        return json_response({
            "stream_id": stream_id,
            "follower_count": stats.get("follower_count", 0),
            "sub_count": stats.get("sub_count", 0),
            "total_donations": stats.get("total_donations", 0)
        })
    except RuntimeError:
        logging.exception("Stream stats storage is not configured")
        return json_response(
            {"error": "Stream stats storage is not configured."},
            503
        )
    except CosmosHttpResponseError:
        logging.exception("Cosmos DB stream stats retrieval failed")
        return json_response(
            {"error": "Failed to retrieve stream stats from Cosmos DB."},
            500
        )


@app.route(route="violations/{violation_id}", methods=["PATCH"], auth_level=func.AuthLevel.ANONYMOUS)
def update_violation(req: func.HttpRequest) -> func.HttpResponse:
    try:
        violation_id = req.route_params.get("violation_id")
        data = req.get_json()

        action = data.get("action")
        moderator_id = data.get("moderatorId")
        notes = data.get("notes", "")

        if action not in ("approve", "reject"):
            return json_response(
                {"error": "Action must be approve or reject"},
                status_code=400
            )

        if not moderator_id:
            return json_response(
                {"error": "moderatorId is required"},
                status_code=400
            )

        container = get_container("violations")

        query = "SELECT * FROM c WHERE c.id = @id"
        items = list(container.query_items(
            query=query,
            parameters=[{"name": "@id", "value": violation_id}],
            enable_cross_partition_query=True
        ))

        if not items:
            return json_response(
                {"error": "Violation not found"},
                status_code=404
            )

        violation = items[0]
        violation["status"] = "approved" if action == "approve" else "rejected"
        violation["moderatorId"] = moderator_id
        violation["moderatorNotes"] = notes
        violation["reviewedAt"] = datetime.datetime.now(
            datetime.timezone.utc
        ).isoformat()

        container.replace_item(
            item=violation["id"],
            body=violation
        )

        return json_response({
            "success": True,
            "violation": violation
        })

    except Exception as e:
        logging.exception("Error updating violation")
        return json_response({"error": str(e)}, status_code=500)


@app.queue_trigger(
    arg_name="msg",
    queue_name="alerts",
    connection="AzureWebJobsStorage"
)
@app.durable_client_input(client_name="client")
async def start_event_from_queue(
    msg: func.QueueMessage,
    client: df.DurableOrchestrationClient
) -> None:
    event_data = json.loads(msg.get_body().decode("utf-8"))
    if not isinstance(event_data, dict):
        raise ValueError("Alert queue messages must contain a JSON object.")

    instance_id = await client.start_new(
        "event_orchestrator",
        None,
        event_data
    )
    logging.info("Started event orchestration %s from alerts queue", instance_id)


@app.orchestration_trigger(context_name="context")
def event_orchestrator(context: df.DurableOrchestrationContext):
    event_data = context.get_input()
    tasks = [
        context.call_activity("update_stats", event_data),
        context.call_activity("send_alert", event_data),
        context.call_activity("log_analytics", event_data)
    ]
    results = yield context.task_all(tasks)
    return {
        "status": "completed",
        "results": results
    }


@app.activity_trigger(input_name="event_data")
def update_stats(event_data: dict) -> dict:
    stream_id = get_stream_id(event_data)
    stats_container = get_activity_container("stats")
    existing_stats = list(stats_container.query_items(
        query="SELECT TOP 1 * FROM c WHERE c.stream_id = @stream_id",
        parameters=[{"name": "@stream_id", "value": stream_id}],
        enable_cross_partition_query=True
    ))

    if existing_stats:
        stats = existing_stats[0]
    else:
        stats = {
            "id": stream_id,
            "stream_id": stream_id,
            "follower_count": 0,
            "sub_count": 0,
            "total_donations": 0
        }

    stats.setdefault("follower_count", 0)
    stats.setdefault("sub_count", 0)
    stats.setdefault("total_donations", 0)

    event_type = event_data.get("type")
    if not isinstance(event_type, str):
        raise ValueError("A stream event type is required.")

    normalized_type = event_type.strip().lower()
    if normalized_type == "follower":
        stats["follower_count"] += 1
    elif normalized_type == "subscription":
        stats["sub_count"] += 1
    elif normalized_type == "donation":
        amount = event_data.get("amount", 0)
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise ValueError("Donation amount must be a number.")
        stats["total_donations"] += amount
    else:
        raise ValueError("Unsupported stream event type: {}".format(event_type))

    stats_container.upsert_item(body=stats)
    return {"status": "updated"}


@app.activity_trigger(input_name="event_data")
def send_alert(event_data: dict) -> dict:
    alert_message = "New {type} from {username}!".format(
        type=event_data.get("type", "event"),
        username=event_data.get("username", "anonymous")
    )
    logging.info("Stream alert: %s", alert_message)
    return {
        "status": "sent",
        "message": alert_message
    }


@app.activity_trigger(input_name="event_data")
def log_analytics(event_data: dict) -> dict:
    document = {
        "id": str(uuid.uuid4()),
        "stream_id": get_stream_id(event_data),
        "type": event_data["type"],
        "username": event_data.get("username"),
        "amount": event_data.get("amount", 0),
        "timestamp": datetime.datetime.now(
            datetime.timezone.utc
        ).isoformat()
    }

    analytics_container = get_activity_container("analytics")
    analytics_container.create_item(body=document)
    return {
        "status": "logged",
        "document_id": document["id"]
    }


@app.route(
    route="event",
    methods=["POST"],
    auth_level=func.AuthLevel.ANONYMOUS
)
@app.durable_client_input(client_name="client")
async def start_event_from_http(
    req: func.HttpRequest,
    client: df.DurableOrchestrationClient
) -> func.HttpResponse:
    try:
        event_data = req.get_json()
    except ValueError:
        return json_response({"error": "Invalid JSON body."}, 400)

    if not isinstance(event_data, dict):
        return json_response({"error": "Request body must be a JSON object."}, 400)

    instance_id = await client.start_new(
        "event_orchestrator",
        None,
        event_data
    )
    logging.info("Started event orchestration %s from HTTP request", instance_id)
    return client.create_check_status_response(req, instance_id)
