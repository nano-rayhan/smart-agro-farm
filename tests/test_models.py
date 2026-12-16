from app.models import Base


def test_expected_tables_are_registered():
    expected = {
        "users", "farms", "cattle", "weight_records", "milk_records",
        "milk_sales", "income", "expenses", "cattle_sales", "medical_records",
        "vaccinations", "feed_types", "feed_purchases", "feed_consumptions",
        "staff", "salary_payments",
    }
    assert expected.issubset(set(Base.metadata.tables))
