"""Development seed script.

Populates the database with sample users and properties for local testing.
Run with: python3 seed.py

Safe to re-run — it checks for existing seed users before inserting.
Uses curated Unsplash photography (free-to-use, license-safe) matched to
each property type, so seeded listings actually look like a real property
marketplace rather than random placeholder art.
"""
from app import create_app
from extensions import db
from models.user import User
from models.property import Property, PropertyImage

SAMPLE_LISTERS = [
    {"full_name": "Ememobong Udo", "email": "ememobong.lister@example.com", "phone": "08031234567"},
    {"full_name": "Chidera Okafor", "email": "chidera.lister@example.com", "phone": "08122345678"},
]

SAMPLE_SEEKERS = [
    {"full_name": "Ifeoma Bassey", "email": "ifeoma.seeker@example.com", "phone": "08033456789"},
]

# Curated, license-safe Unsplash photography matched by property type, so
# seeded listings look like a real, polished marketplace rather than
# random placeholder art. Each entry can list more than one photo — the
# first becomes the main/cover image.
SAMPLE_PROPERTIES = [
    {
        "title": "Modern 2-Bedroom Flat in Uyo",
        "description": "A bright, well-ventilated 2-bedroom flat close to the University of Uyo. "
                        "Tiled floors, fitted kitchen, and 24/7 security in a gated estate.",
        "property_type": "Flat", "location": "Uyo, Akwa Ibom", "price": 850000,
        "bedrooms": 2, "bathrooms": 2,
        "images": [
            "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?auto=format&fit=crop&w=1000&q=80",
            "https://images.unsplash.com/photo-1554995207-c18c203602cb?auto=format&fit=crop&w=1000&q=80",
        ],
    },
    {
        "title": "Self-Contained Studio Near Ikot Ekpene Road",
        "description": "Compact self-contained apartment, ideal for a single professional or student. "
                        "Prepaid meter, running water, tarred access road.",
        "property_type": "Self-contained", "location": "Ikot Ekpene, Akwa Ibom", "price": 320000,
        "bedrooms": 1, "bathrooms": 1,
        "images": [
            "https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?auto=format&fit=crop&w=1000&q=80",
        ],
    },
    {
        "title": "Spacious 4-Bedroom Duplex, Lekki Phase 1",
        "description": "Newly built duplex with a boys' quarters, ample parking space, and a private "
                        "compound. Serviced estate with borehole water and 24-hour power.",
        "property_type": "Duplex", "location": "Lekki, Lagos", "price": 4500000,
        "bedrooms": 4, "bathrooms": 5,
        "images": [
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=1000&q=80",
            "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1000&q=80",
            "https://images.unsplash.com/photo-1600566753190-17f0baa2a6c3?auto=format&fit=crop&w=1000&q=80",
        ],
    },
    {
        "title": "Affordable Room & Parlour in Rumuola",
        "description": "Clean and secure room and parlour self-contained apartment. Close to major "
                        "roads and markets. Suitable for a small family or couple.",
        "property_type": "Room", "location": "Port Harcourt, Rivers", "price": 400000,
        "bedrooms": 1, "bathrooms": 1,
        "images": [
            "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?auto=format&fit=crop&w=1000&q=80",
        ],
    },
    {
        "title": "3-Bedroom Bungalow with Garden, Abuja",
        "description": "Well-maintained bungalow in a quiet residential neighborhood, featuring a "
                        "private garden, ample compound space, and modern fittings throughout.",
        "property_type": "Bungalow", "location": "Gwarinpa, Abuja", "price": 2800000,
        "bedrooms": 3, "bathrooms": 3,
        "images": [
            "https://images.unsplash.com/photo-1568605114967-8130f3a36994?auto=format&fit=crop&w=1000&q=80",
            "https://images.unsplash.com/photo-1583608205776-bfd35f0d9f83?auto=format&fit=crop&w=1000&q=80",
        ],
    },
    {
        "title": "Commercial Shop Space, Aba Road",
        "description": "Ground-floor shop space on a busy commercial strip, perfect for retail or a "
                        "small business. High foot traffic and easy customer access.",
        "property_type": "Shop", "location": "Port Harcourt, Rivers", "price": 600000,
        "bedrooms": 0, "bathrooms": 1,
        "images": [
            "https://images.unsplash.com/photo-1441986300917-64674bd600d8?auto=format&fit=crop&w=1000&q=80",
        ],
    },
]


def run_seed():
    app = create_app()
    with app.app_context():
        listers = []
        for data in SAMPLE_LISTERS:
            user = User.query.filter_by(email=data["email"]).first()
            if not user:
                user = User(full_name=data["full_name"], email=data["email"], phone=data["phone"], role="lister")
                user.set_password("password123")
                db.session.add(user)
                db.session.flush()
            listers.append(user)

        for data in SAMPLE_SEEKERS:
            user = User.query.filter_by(email=data["email"]).first()
            if not user:
                user = User(full_name=data["full_name"], email=data["email"], phone=data["phone"], role="seeker")
                user.set_password("password123")
                db.session.add(user)

        if not User.query.filter_by(role="admin").first():
            admin = User(full_name="Rentora Admin", email="admin@rentora.example.com",
                         phone="08000000000", role="admin")
            admin.set_password("adminpass123")
            db.session.add(admin)

        db.session.commit()

        if Property.query.count() == 0:
            for i, data in enumerate(SAMPLE_PROPERTIES):
                lister = listers[i % len(listers)]
                images = data.pop("images")
                prop = Property(lister_id=lister.id, status="Available", **data)
                db.session.add(prop)
                db.session.flush()

                for image_url in images:
                    db.session.add(PropertyImage(property_id=prop.id, image_url=image_url))

            db.session.commit()
            print(f"Seeded {len(SAMPLE_PROPERTIES)} properties.")
        else:
            print("Properties already exist — skipped property seeding.")

        print("Seed complete.")
        print("Sample lister login: ememobong.lister@example.com / password123")
        print("Sample seeker login: ifeoma.seeker@example.com / password123")
        print("Admin login: admin@rentora.example.com / adminpass123")


if __name__ == "__main__":
    run_seed()
