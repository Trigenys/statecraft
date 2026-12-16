//! Narrow Godot adapter: trusted lab commands and read-only snapshots, no SQL surface.
use godot::prelude::*;
use godot::classes::RefCounted;
use rusqlite::Connection;
use statecraft_native_storage as storage;
use std::path::Path;

#[derive(GodotClass)]
#[class(init, base=RefCounted)]
struct StatecraftBridge {
    db: Option<Connection>,
}
fn result_string<T>(result: Result<T,Box<dyn std::error::Error>>, f:impl FnOnce(T)->String)->GString {
    match result {Ok(v)=>GString::from(f(v).as_str()),Err(_)=>GString::from("ERR")}
}
#[godot_api]
impl StatecraftBridge {
    #[func]
    fn open_lab(&mut self,path:GString)->GString {
        if self.db.is_some(){return GString::from("ERR");}
        match storage::open(Path::new(&path.to_string())){
            Ok(db)=>{self.db=Some(db);GString::from("OK")},
            Err(_)=>GString::from("ERR")
        }
    }
    #[func]
    fn close_lab(&mut self){self.db=None;}
    #[func]
    fn create_world(&mut self,world:GString)->GString {
        let Some(db)=self.db.as_mut() else {return GString::from("ERR");};
        result_string(storage::init(db,&world.to_string()), |_|"OK".into())
    }
    #[func]
    fn submit(&mut self,world:GString,id:GString,tick:i64,priority:i32,delta:i64)->GString {
        let Some(db)=self.db.as_mut() else {return GString::from("ERR");};
        let cmd=storage::Command{world:world.to_string(),id:id.to_string(),tick,priority,delta};
        result_string(storage::enqueue(db,&cmd), |_|"OK".into())
    }
    #[func]
    fn advance_to(&mut self,world:GString,tick:i64)->GString {
        let Some(db)=self.db.as_mut() else {return GString::from("ERR");};
        result_string(storage::advance(db,&world.to_string(),tick), |_|"OK".into())
    }
    #[func]
    fn execute(&mut self,world:GString,id:GString)->GString {
        let Some(db)=self.db.as_mut() else {return GString::from("ERR");};
        result_string(storage::dispatch(db,&world.to_string(),&id.to_string(),false), |v|v.into())
    }
    #[func]
    fn project(&mut self,world:GString)->GString {
        let Some(db)=self.db.as_mut() else {return GString::from("ERR");};
        result_string(storage::snapshot(db,&world.to_string()), |v|v)
    }
}
struct Extension;
#[gdextension]
unsafe impl ExtensionLibrary for Extension {}
