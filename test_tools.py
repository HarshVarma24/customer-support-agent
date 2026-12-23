from app.services.tools import check_refund_eligibility

if __name__ == "__main__":
    print("ORD101:", check_refund_eligibility("ORD101"))
    print("ORD102:", check_refund_eligibility("ORD102"))
    print("ORD103:", check_refund_eligibility("ORD103"))
    print("ORD999:", check_refund_eligibility("ORD999"))