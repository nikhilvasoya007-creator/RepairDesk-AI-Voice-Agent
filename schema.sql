CREATE TABLE IF NOT EXISTS customers(id int PRIMARY KEY, name text NOT NULL, suppressed boolean DEFAULT false);
CREATE TABLE IF NOT EXISTS technicians(name text PRIMARY KEY);
CREATE TABLE IF NOT EXISTS visits(id int PRIMARY KEY REFERENCES customers, day date NOT NULL, original_slot time, status text NOT NULL);
CREATE TABLE IF NOT EXISTS waiting_list(id int PRIMARY KEY REFERENCES customers, position int UNIQUE, placed boolean);
CREATE TABLE IF NOT EXISTS responses(id int REFERENCES customers, attempt int, key text, reason text, PRIMARY KEY(id,attempt));
CREATE TABLE IF NOT EXISTS schedule(tech text REFERENCES technicians, day date, slot time, id int REFERENCES visits, PRIMARY KEY(tech,day,slot), UNIQUE(day,id));
