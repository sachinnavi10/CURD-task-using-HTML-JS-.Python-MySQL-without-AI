CREATE DATABASE IF NOT EXISTS curd_python
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE curd_python;

CREATE TABLE IF NOT EXISTS users (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    firstName VARCHAR(100) NOT NULL,
    lastName VARCHAR(100) NOT NULL,
    emailId VARCHAR(254) NOT NULL,
    `password` VARCHAR(255) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_users_emailId (emailId)
);
