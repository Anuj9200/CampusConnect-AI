from app import app
from models import FAQ

with app.app_context():
    faqs = FAQ.query.all()

    print("Total FAQs:", len(faqs))

    for faq in faqs:
        print(faq.faq_id, faq.question, faq.department_id)