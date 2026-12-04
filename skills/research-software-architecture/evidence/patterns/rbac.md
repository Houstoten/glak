# Role-Based Access Control (RBAC)

Control system access by assigning users to named roles that encapsulate permissions, reducing administrative complexity and enforcing least privilege through organizational role-to-permission mappings.

Also called: RBAC, Role-Based Authorization, NIST RBAC, Role-Based Security

## Problem
In any non-trivial system, directly managing per-user permissions becomes untenable as the number of users, resources, and operations grows. With N users and M permissions, direct assignment requires managing up to N x M relationships — adding a new employee means individually configuring every permission they need.

## How it works
Introduce an indirection layer — the role — between users and permissions. Users are assigned to named roles representing organizational job functions (admin, editor, viewer), and each role encapsulates a set of permissions governing allowed operations on resources (read:orders, delete:users). The core model (NIST RBAC0) defines users, roles, permissions, and sessions as formal sets with user-role assignment (UA) and permission-role assignment (PA) as many-to-many mappings.

## Fits when
- Organizations with stable, well-defined job functions that rarely change
- Systems where compliance requirements mandate demonstrable access control (SOX, HIPAA, PCI-DSS, GDPR)
- Applications with a manageable number of distinct roles, typically fewer than 20-30 per tenant
- Multi-tenant SaaS platforms where each tenant needs standard role tiers (owner, admin, member, viewer) with limited customization

## Leave it out when
- Systems requiring highly dynamic, context-dependent access decisions based on time-of-day, geolocation, or device trust level — use ABAC instead
- Collaborative platforms where access depends on resource ownership and relationships such as documents created or shared — use ReBAC instead
- Applications where every user has unique permission requirements that cannot be meaningfully grouped into roles
- Rapidly evolving organizations where roles and responsibilities change weekly, negating RBAC's administrative benefits

## Costs
- In large organizations the number of roles can grow exponentially as unique permission combinations multiply — 500 tenants with 10 custom roles each produces 5,000 unmanageable roles
- RBAC cannot natively express conditions based on time, location, resource ownership, or other runtime attributes without augmentation by ABAC
- Because roles are coarse-grained, users often receive more permissions than strictly needed — a marketing role might include both newsletter publishing and analytics access
- Deep role inheritance chains make it difficult to reason about effective permissions and changes to a parent role cascade unintentionally to all children
