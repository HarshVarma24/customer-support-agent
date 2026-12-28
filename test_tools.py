from app.services.tools import create_refund_request

if __name__ == "__main__":
    for i in range(2):
        result = create_refund_request(
            order_id="ORD103",
            thread_id="idempotency_test",
            operation_id="test_call_001"
        )

        print(result)