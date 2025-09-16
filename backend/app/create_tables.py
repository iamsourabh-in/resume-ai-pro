from .db import engine, Base
from .models import Template, Resume
from sqlalchemy.exc import IntegrityError
import os


def init_db(load_example: bool = True):
    Base.metadata.create_all(bind=engine)
    if load_example:
        # Load example template into DB if not present
        from .db import SessionLocal
        from .models import Template
        session = SessionLocal()
        try:
            exists = session.query(Template).filter(Template.id == 'classic-1').first()
            if not exists:
                with open(os.path.join(os.path.dirname(__file__), 'templates', 'example_classic.html'), 'r') as f:
                    html = f.read()
                t = Template(id='classic-1', name='Classic Clean', description='Classic template', html=html, css='')
                session.add(t)
                session.commit()
        except IntegrityError:
            session.rollback()
        finally:
            session.close()


if __name__ == '__main__':
    init_db()
