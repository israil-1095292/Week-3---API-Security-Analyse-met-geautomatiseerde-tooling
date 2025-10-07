-- Voeg nieuwe kolommen toe aan Ervaringsdeskundigen tabel
ALTER TABLE Ervaringsdeskundigen ADD COLUMN onderzoek_types TEXT;
ALTER TABLE Ervaringsdeskundigen ADD COLUMN benadering_voorkeur TEXT;
ALTER TABLE Ervaringsdeskundigen ADD COLUMN kleurvoorkeur TEXT DEFAULT '#ffffff';

-- Voeg nieuwe beperkingen toe
INSERT INTO Beperkingen (naam) VALUES 
-- Auditieve beperkingen
('Doof'),
('Slechthorend'),
('Doofblind'),
-- Visuele beperkingen
('Blind'),
('Slechtziend'),
('Kleurenblind'),
-- Motorische / lichamelijke beperkingen
('Amputatie en mismaaktheid'),
('Artritis'),
('Fibromyalgie'),
('Reuma'),
('Verminderde handvaardigheid'),
('Spierdystrofie'),
('RSI'),
('Tremor en Spasmen'),
('Quadriplegie of tetraplegie'),
-- Cognitieve / neurologische beperkingen
('ADHD'),
('Autisme'),
('Dyslexie'),
('Dyscalculie'),
('Leerstoornis'),
('Geheugen beperking'),
('Multiple Sclerose'),
('Epilepsie'),
('Migraine'); 