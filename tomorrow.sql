SELECT s.tech, s.slot, c.name
FROM schedule s JOIN customers c ON c.id=s.id
WHERE s.day=(CURRENT_TIMESTAMP AT TIME ZONE 'Asia/Kolkata')::date+1
ORDER BY s.tech,s.slot;
