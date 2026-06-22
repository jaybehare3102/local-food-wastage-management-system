Create DATABASE food_waistage_management;

use food_waistage_management;


CREATE TABLE providers (
    Provider_ID INT PRIMARY KEY,
    Name VARCHAR(150) NOT NULL,
    Type VARCHAR(50),
    Address VARCHAR(255),
    Pin_Code INT,
    City VARCHAR(100),
    Contact VARCHAR(50)
);

CREATE TABLE receivers (
    Receiver_ID INT PRIMARY KEY,
    Name VARCHAR(150) NOT NULL,
    Type VARCHAR(50),
    City VARCHAR(100),
    Contact VARCHAR(50)
);


CREATE TABLE food_listings (
    Food_ID INT PRIMARY KEY,
    Food_Name VARCHAR(100),
    Quantity INT,
    Expiry_Date DATE,
    Provider_ID INT,
    Provider_Type VARCHAR(50),
    Location VARCHAR(100),
    Food_Type VARCHAR(50),
    Meal_Type VARCHAR(50)
);


CREATE TABLE claims (
    Claim_ID INT PRIMARY KEY,
    Food_ID INT,
    Receiver_ID INT,
    Status VARCHAR(30),
    Date DATE,
    Time TIME
);

SHOW VARIABLES LIKE 'secure_file_priv';

SET GLOBAL local_infile = 1;

LOAD DATA LOCAL INFILE 'F:/labmatrix projects/Local Food Wastage Management System/Cleaned Data/providers_data.csv'
INTO TABLE providers
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'F:/labmatrix projects/Local Food Wastage Management System/Cleaned Data/receivers_data.csv'
INTO TABLE receivers
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'F:/labmatrix projects/Local Food Wastage Management System/Cleaned Data/food_listings_data.csv'
INTO TABLE food_listings
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 ROWS;


LOAD DATA LOCAL INFILE 'F:/labmatrix projects/Local Food Wastage Management System/Cleaned Data/claims_data.csv'
INTO TABLE claims
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 ROWS;

SELECT 
    COUNT(*)
FROM
    providers;
SELECT 
    COUNT(*)
FROM
    receivers;
SELECT 
    COUNT(*)
FROM
    food_listings;
SELECT 
    COUNT(*)
FROM
    claims;

-- having doubt whether the data is having all the foregion and primary keys so we run 

SELECT 
    COUNT(*)
FROM
    food_listings f
        LEFT JOIN
    providers p ON f.Provider_ID = p.Provider_ID
WHERE
    p.Provider_ID IS NULL;

SELECT 
    COUNT(*)
FROM
    claims c
        LEFT JOIN
    food_listings f ON c.Food_ID = f.Food_ID
WHERE
    f.Food_ID IS NULL;

SELECT 
    COUNT(*)
FROM
    claims c
        LEFT JOIN
    receivers r ON c.Receiver_ID = r.Receiver_ID
WHERE
    r.Receiver_ID IS NULL;

-- creating relationships 

ALTER TABLE food_listings
ADD CONSTRAINT fk_provider
FOREIGN KEY (Provider_ID)
REFERENCES providers(Provider_ID);

ALTER TABLE claims
ADD CONSTRAINT fk_food
FOREIGN KEY (Food_ID)
REFERENCES food_listings(Food_ID);

ALTER TABLE claims
ADD CONSTRAINT fk_receiver
FOREIGN KEY (Receiver_ID)
REFERENCES receivers(Receiver_ID);

-- sql quaries for analytics

SELECT 
    city, COUNT(*) AS total_providers
FROM
    providers
GROUP BY city
ORDER BY total_providers DESC;

-- number of recivers in each city

SELECT 
    city, COUNT(*) AS total_recivers
FROM
    receivers
GROUP BY city
ORDER BY total_recivers DESC;

-- most contributed food type

SELECT 
    p.type, SUM(f.quantity) AS total_qty
FROM
    providers p
        JOIN
    food_listings f ON p.Provider_ID = f.provider_ID
GROUP BY p.type
ORDER BY total_qty DESC;


-- contact info of providers city wise 

SELECT 
    Name, Address, Pin_Code, Contact
FROM
    providers
WHERE
    city = 'Valentineside';

-- which reciver claimed most food

SELECT 
    r.Receiver_ID, r.Name, COUNT(c.Claim_ID) AS total_claim
FROM
    receivers r
        JOIN
    claims c ON r.Receiver_ID = c.Receiver_ID
GROUP BY r.Receiver_id , r.Name
ORDER BY total_claim DESC;

-- total quantity of food available from all provider

SELECT 
    SUM(Quantity) AS Total_available_food
FROM
    food_listings;

-- which city has the most food listing 

SELECT 
    p.city, COUNT(Food_ID) AS total_listing
FROM
    providers p
        JOIN
    food_listings f ON P.Provider_ID = f.Provider_ID
GROUP BY city
ORDER BY total_listing DESC
;


-- most commonly available foof type

SELECT 
    food_type, COUNT(*) AS total_listings
FROM
    food_listings
GROUP BY food_type
ORDER BY total_listings DESC;


-- total claims made for each food item

SELECT 
    f.Food_Name, COUNT(c.Claim_ID) AS total_claims
FROM
    claims c
        JOIN
    food_listings f ON f.Food_ID = c.Food_ID
GROUP BY f.Food_Name
ORDER BY total_claims DESC;


-- which provider has the highest number of successfull claims 

SELECT 
    p.Provider_ID, p.Name, COUNT(c.Claim_ID) successfull_claims
FROM
    providers p
        JOIN
    food_listings f ON p.Provider_ID = F.Provider_ID
        JOIN
    claims c ON c.Food_ID = f.Food_id
GROUP BY p.Provider_ID , p.Name
ORDER BY successfull_claims DESC;


-- percentage of completed vs pending vs cancled claims

SELECT 
    Status,
    COUNT(*) AS total_claims,
    ROUND(COUNT(*) * 100 / (SELECT 
                    COUNT(*)
                FROM
                    Claims),
            2) AS percantage
FROM
    claims
GROUP BY status;

-- avarage quantity of food claimed per reciver

SELECT 
    r.Receiver_ID,
    r.Name,
    ROUND(AVG(f.Quantity), 2) AS avg_quantity_claimed
FROM
    receivers r
        JOIN
    claims c ON r.Receiver_ID = c.Receiver_ID
        JOIN
    food_listings f ON f.Food_ID = c.Food_ID
GROUP BY r.Receiver_ID , r.Name
ORDER BY avg_quantity_claimed DESC;


-- which meal type is claimed most

SELECT 
    f.Meal_Type, COUNT(c.Claim_ID) AS total_claims
FROM
    food_listings f
        JOIN
    claims c ON f.Food_ID = C.Food_ID
GROUP BY f.Meal_Type
ORDER BY total_claims DESC;

-- total qty of food donated by each provider

SELECT 
    p.provider_ID, p.Name, SUM(f.Quantity) AS Total_Donated
FROM
    providers p
        JOIN
    food_listings f ON p.provider_ID = f.Provider_ID
GROUP BY p.provider_ID , p.Name
ORDER BY Total_Donated DESC;

-- claims success rate

SELECT 
    ROUND(COUNT(CASE
                WHEN status = 'Completed' THEN 1
            END) * 100.0 / COUNT(*),
            2) AS success_rate
FROM
    claims;