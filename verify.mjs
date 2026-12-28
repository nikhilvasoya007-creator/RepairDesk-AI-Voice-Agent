import {PGlite} from '@electric-sql/pglite';
import {readFileSync as read} from 'node:fs';
const db=new PGlite();
await db.exec(read('schema.sql','utf8'));
const inserts=JSON.parse(read('evidence/statements.json','utf8'));
for(const [stmt,args] of inserts){
 let i=0;
 await db.query(stmt.replaceAll('%s',()=>'$'+(++i)),args);
}
console.table((await db.query(read('tomorrow.sql','utf8'))).rows);
try {
 await db.exec("UPDATE schedule SET tech='Asha' WHERE tech='Dev' AND slot='09:00'");
 throw Error("Conflict accepted or no row");
} catch(e){
 if(e.code!=='23505')throw e;
 console.log('Duplicate rejected',e.code,e.constraint);
}
await db.close();
