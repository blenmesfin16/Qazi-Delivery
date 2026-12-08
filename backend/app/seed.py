from decimal import Decimal
from passlib.context import CryptContext
from app.database import SessionLocal
from app.models import (
    User, UserRole, CustomerAddress, Merchant, Category, Product, Rider
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def seed_data():
    db = SessionLocal()
    try:
        # Idempotent check: skip if admin already exists
        if db.query(User).filter(User.email == "admin@qazidelivery.local").first():
            print("Database already seeded. Skipping.")
            return

        default_pw = hash_password("Password123!")

        # 1. One Administrator Account
        admin = User(
            full_name="System Admin",
            email="admin@qazidelivery.local",
            phone="+251900000001",
            password_hash=default_pw,
            role=UserRole.ADMIN,
        )
        db.add(admin)

        # 2. Two Merchant Accounts & Two Active Merchants
        merchant_user_1 = User(
            full_name="Selam Tadesse",
            email="merchant1@qazidelivery.local",
            phone="+251900000002",
            password_hash=default_pw,
            role=UserRole.MERCHANT,
        )
        merchant_user_2 = User(
            full_name="Dawit Bekele",
            email="merchant2@qazidelivery.local",
            phone="+251900000003",
            password_hash=default_pw,
            role=UserRole.MERCHANT,
        )
        db.add_all([merchant_user_1, merchant_user_2])
        db.flush()

        merchant_a = Merchant(
            owner_user_id=merchant_user_1.id,
            name="Habesha Kitchen",
            description="Traditional and modern Ethiopian dishes",
            phone="+251911000001",
            address="Bole Road, Block 4",
            is_active=True,
        )
        merchant_b = Merchant(
            owner_user_id=merchant_user_2.id,
            name="City Burger & Grill",
            description="Fresh burgers, fries, and cold drinks",
            phone="+251911000002",
            address="Piassa Main Street",
            is_active=True,
        )
        db.add_all([merchant_a, merchant_b])
        db.flush()

        # 3. Three Customer Accounts + One Address Each
        customers_info = [
            ("Hanna Alemu", "customer1@qazidelivery.local", "+251900000004", "Kebele 03, House 142"),
            ("Yonas Girma", "customer2@qazidelivery.local", "+251900000005", "Arada Subcity, Apt 4B"),
            ("Meron Haile", "customer3@qazidelivery.local", "+251900000006", "Kazanchis Street, Villa 9"),
        ]
        for name, email, phone, addr in customers_info:
            cust = User(
                full_name=name,
                email=email,
                phone=phone,
                password_hash=default_pw,
                role=UserRole.CUSTOMER,
            )
            db.add(cust)
            db.flush()
            db.add(CustomerAddress(
                customer_id=cust.id,
                label="Home",
                address_line=addr,
                city="Launch City",
                is_default=True,
            ))

        # 4. Three Rider Accounts (Two Available, One Unavailable)
        riders_info = [
            ("Abebe Kebede", "rider1@qazidelivery.local", "+251900000007", "Motorbike", True),
            ("Tariku Mekonnen", "rider2@qazidelivery.local", "+251900000008", "Motorbike", True),
            ("Bereket Tesfaye", "rider3@qazidelivery.local", "+251900000009", "Bicycle", False),
        ]
        for name, email, phone, vehicle, avail in riders_info:
            r_user = User(
                full_name=name,
                email=email,
                phone=phone,
                password_hash=default_pw,
                role=UserRole.RIDER,
            )
            db.add(r_user)
            db.flush()
            db.add(Rider(
                user_id=r_user.id,
                vehicle_type=vehicle,
                is_available=avail,
                is_active=True,
            ))

        # 5. Categories & At Least 5 Products per Merchant (ETB)
        cat_traditional = Category(name="Traditional Meals")
        cat_fastfood = Category(name="Burgers & Wraps")
        cat_drinks = Category(name="Beverages")
        db.add_all([cat_traditional, cat_fastfood, cat_drinks])
        db.flush()

        products = [
            # Merchant A (5 products)
            Product(merchant_id=merchant_a.id, category_id=cat_traditional.id, name="Special Beyaynetu", description="Assorted fasting platter", price=Decimal("220.00"), is_available=True),
            Product(merchant_id=merchant_a.id, category_id=cat_traditional.id, name="Doro Wat Combo", description="Spicy chicken stew with egg", price=Decimal("450.00"), is_available=True),
            Product(merchant_id=merchant_a.id, category_id=cat_traditional.id, name="Special Kitfo", description="Minced beef with ayib and gomen", price=Decimal("480.00"), is_available=True),
            Product(merchant_id=merchant_a.id, category_id=cat_traditional.id, name="Beef Tibs", description="Sauteed beef cubes with rosemary", price=Decimal("390.00"), is_available=True),
            Product(merchant_id=merchant_a.id, category_id=cat_drinks.id, name="Fresh Avocado Juice", description="Chilled layered fruit juice", price=Decimal("95.00"), is_available=True),
            # Merchant B (5 products)
            Product(merchant_id=merchant_b.id, category_id=cat_fastfood.id, name="Double Cheese Burger", description="Two beef patties with cheddar", price=Decimal("360.00"), is_available=True),
            Product(merchant_id=merchant_b.id, category_id=cat_fastfood.id, name="Crispy Chicken Wrap", description="Spiced chicken fillet wrap", price=Decimal("290.00"), is_available=True),
            Product(merchant_id=merchant_b.id, category_id=cat_fastfood.id, name="Loaded French Fries", description="Crispy fries with house sauce", price=Decimal("150.00"), is_available=True),
            Product(merchant_id=merchant_b.id, category_id=cat_fastfood.id, name="Club Sandwich", description="Triple decker toasted sandwich", price=Decimal("310.00"), is_available=True),
            Product(merchant_id=merchant_b.id, category_id=cat_drinks.id, name="Iced Lemon Tea", description="Refreshing house brewed tea", price=Decimal("80.00"), is_available=True),
        ]
        db.add_all(products)

        db.commit()
        print("Seed data inserted successfully! Default password for all demo accounts: Password123!")
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
