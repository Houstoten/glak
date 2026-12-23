# Data Mapper

Use a separate layer to move data between objects and tables, so that the objects contain business code and do not know how they are stored.

Also called: Data Mapper ORM, Object-Relational Mapper, ORM, Entity Manager, Persistence Ignorance

## In a real project: Sylius/Sylius
Sylius, an online shop platform in PHP on the Symfony framework.

- What it does: The order is a plain class with rules, such as adding an item and calculating the total. Separate XML files tell Doctrine, the mapping library, how its fields fit the table.
- Limits: The class still uses Doctrine's collection type, so it is not fully free of the library. Most applications write the mapping in the class itself. Sylius is a base that other shops extend and change.
- A business rule without SQL and without a save method. https://github.com/Sylius/Sylius/blob/59f48eda11c0/src/Sylius/Component/Order/Model/Order.php#L128-L139
- The table and column names are only in this file. https://github.com/Sylius/Sylius/blob/59f48eda11c0/src/Sylius/Bundle/OrderBundle/Resources/config/doctrine/model/Order.orm.xml#L20-L30
- 2022-03-25 (pull request, merged): "Remove flush() from handlers." The pull request added a decision record. A flush writes all changes collected so far, so a flush inside a handler can save an unfinished state. The transaction is now placed around the handler. https://github.com/Sylius/Sylius/pull/13795

## Problem
Objects and tables have different shapes. An order object has a list of lines and methods, while the database has rows and foreign keys. If the object contains its own SQL or save method, a change of table changes the business class, and testing a price rule needs a database.

## How it works
Let a mapper read rows, create objects from them, and write changes back. The business class is ordinary code without a save method. Today the mapper is nearly always a library, called an object-relational mapper (ORM): Hibernate, Entity Framework Core, SQLAlchemy, Doctrine or MikroORM. You describe in annotations, a separate file or code how fields match columns. You then load and store through a session or entity manager. It keeps one object for each row and collects the changes (unit of work), and writes them when you commit or flush.

## Fits when
- The business rules are rich, and objects do not match tables one to one
- The framework or language already uses such an ORM, as with Spring, .NET or Symfony
- An existing database has a shape that you cannot change

## Leave it out when
- Most screens read and save one table; use the ORM of your framework with active-record, or a query builder
- The work is reports or bulk changes; write SQL
- You would write your own mapping library; use an existing one

## Costs
- More to learn than an object with a save method, such as when changes are flushed
- Hidden queries, above all one extra query for each item in a list (N+1)
- Not a good fit for large reports and mass updates

## Instead of it
- [Active Record](active-record.md): Take it when objects match tables closely and the framework offers it. The object saves itself, which is less to learn.
