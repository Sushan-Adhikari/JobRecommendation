"""Deletes all data and makes an empty database. With --demo it also adds a company, four jobs and a job seeker."""
import os
import secrets
import sys

from app import app, db
from database import CompanyProfile, Job, Role, User


def reset(demo=False):
    """Returns the names and passwords of the new accounts."""
    db.drop_all()
    db.create_all()
    roles = {name: Role(name=name, description=text) for name, text in [
        ('user', 'Regular job seeker'), ('company', 'Company posting jobs'), ('admin', 'Administrator')]}
    db.session.add_all(roles.values())
    accounts = {}

    def account(name, role, **fields):
        accounts[name] = os.environ.get(f'{name.upper()}_PASSWORD') or secrets.token_urlsafe(9)
        user = User(username=name, email=f'{name}@example.com', roles=[roles[role]], **fields)
        user.set_password(accounts[name])
        db.session.add(user)
        return user

    account('admin', 'admin')
    if demo:
        seeker = account('seeker', 'user', location='Kathmandu, Bagmati, Nepal', hours_per_week=30, remote_preference=True,
                         hybrid_preference=True, educational_background='Computer engineering, Python, SQL, machine learning')
        seeker.set_accommodations_list(['flexible hours'])
        company = CompanyProfile(user=account('company', 'company'), company_name='Himal Software (made up)',
                                 location='Kathmandu, Bagmati, Nepal')
        company.set_industry_list(['Software'])
        db.session.add(company)
        for number, (role, hours, mode, place, skills, help_) in enumerate([
            ('Python developer', 30, 'hybrid', 'Kathmandu, Bagmati, Nepal', ['Python', 'SQL', 'Flask'], ['flexible hours']),
            ('Data analyst', 40, 'remote', 'Pokhara, Gandaki, Nepal', ['SQL', 'statistics', 'machine learning'], []),
            ('Office manager', 40, 'in-person', 'Kathmandu, Bagmati, Nepal', ['accounting', 'planning'], ['step-free access']),
            ('Graphic designer', 20, 'remote', 'Lalitpur, Bagmati, Nepal', ['illustration', 'typography'], ['flexible hours']),
        ], 1):
            job = Job(id=f'demo{number}', company=company, company_name=company.company_name, role_name=role,
                      weekly_hours=hours, work_mode=mode, location=place, job_type='Full-time' if hours > 30 else 'Part-time')
            job.set_industry_list(['Software'])
            job.set_qualifications_list(skills)
            job.set_accommodations_list(help_)
            db.session.add(job)
    db.session.commit()
    return accounts


if __name__ == '__main__':
    with app.app_context():
        print('New database. Write these passwords down, they are not shown again:')
        for name, password in reset('--demo' in sys.argv).items():
            print(f'  {name}: {password}')
