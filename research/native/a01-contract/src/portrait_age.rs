//! Research-only read projection from owner-supplied calendar dates.
//! No wall clock, logical tick conversion, owner mutations or legal age decisions.
use crate::Result;
#[derive(Clone,Copy,Debug,PartialEq,Eq,PartialOrd,Ord)]
pub struct CalendarDate { year:u16, month:u8, day:u8 }
impl CalendarDate {
    pub fn new(year:u16,month:u8,day:u8)->Result<Self>{
        if year==0 || year>9999 {return Err("invalid year");}
        let leap=year%4==0 && (year%100!=0 || year%400==0);
        let max=match month {1|3|5|7|8|10|12=>31,4|6|9|11=>30,2 if leap=>29,2=>28,_=>return Err("invalid month")};
        if day==0 || day>max {return Err("invalid day");}
        Ok(Self{year,month,day})
    }
}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct PortraitAge {pub completed_years:u16,pub visual_years:u16,pub morph_basis_points:i32,pub gray_basis_points:u16}
pub fn portrait_age(birth:CalendarDate,as_of:CalendarDate)->Result<PortraitAge>{
    if as_of<birth{return Err("birth after scenario date");}
    // Feb 29 birthdays use March 1 in non-leap years for this visual projection only.
    let completed=as_of.year-birth.year-u16::from((as_of.month,as_of.day)<(birth.month,birth.day));
    if completed<18{return Err("adult portrait unsupported");}
    let visual=completed.min(100);
    let offset=i32::from(visual)-40;
    let morph=offset*10000/if offset<0{22}else{60};
    let gray=((i32::from(visual)-45)*10000/40).clamp(0,8500) as u16;
    Ok(PortraitAge{completed_years:completed,visual_years:visual,morph_basis_points:morph,gray_basis_points:gray})
}
#[cfg(test)]
mod tests{
    use super::*;
    fn d(y:u16,m:u8,n:u8)->CalendarDate{CalendarDate::new(y,m,n).unwrap()}
    #[test]fn birthday_boundary(){
        let b=d(1980,6,20);
        assert_eq!(portrait_age(b,d(2020,6,19)).unwrap().completed_years,39);
        assert_eq!(portrait_age(b,d(2020,6,20)).unwrap().morph_basis_points,0);
    }
    #[test]fn leap_day(){
        let b=d(2000,2,29);
        assert_eq!(portrait_age(b,d(2025,2,28)).unwrap().completed_years,24);
        assert_eq!(portrait_age(b,d(2025,3,1)).unwrap().completed_years,25);
        assert!(CalendarDate::new(1900,2,29).is_err());
    }
    #[test]fn bounds(){
        let b=d(1900,1,1);
        assert!(portrait_age(b,d(1917,12,31)).is_err());
        assert_eq!(portrait_age(b,d(1918,1,1)).unwrap().morph_basis_points,-10000);
        let p=portrait_age(b,d(2020,1,1)).unwrap();
        assert_eq!((p.completed_years,p.visual_years,p.morph_basis_points,p.gray_basis_points),(120,100,10000,8500));
        assert!(portrait_age(b,d(1899,1,1)).is_err());
    }
    #[test]fn deterministic(){let b=d(1980,1,1);let a=d(2045,1,1);assert_eq!(portrait_age(b,a),portrait_age(b,a));}
}
