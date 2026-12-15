//! Policy gate experiment. D05 legal authority remains independently required.
use cedar_policy::{Authorizer,Context,Decision,Entities,EntityUid,PolicySet,Request};
pub fn permits(principal:&str,action:&str,resource:&str,policy:&str)->Result<bool,String>{
 let p:EntityUid=principal.parse().map_err(|e|format!("{e}"))?;
 let a:EntityUid=action.parse().map_err(|e|format!("{e}"))?;
 let r:EntityUid=resource.parse().map_err(|e|format!("{e}"))?;
 let policies:PolicySet=policy.parse().map_err(|e|format!("{e}"))?;
 let q=Request::new(p,a,r,Context::empty(),None).map_err(|e|format!("{e}"))?;
 let response=Authorizer::new().is_authorized(&q,&policies,&Entities::empty());
 Ok(response.decision()==Decision::Allow && response.diagnostics().errors().next().is_none())
}
#[cfg(test)]mod tests{
 use super::*;
 #[test]fn least_privilege_and_forbid(){
  let p=r#"permit(principal == Office::"roads",action == Action::"propose",resource == Sector::"roads");"#;
  assert!(permits(r#"Office::"roads""#,r#"Action::"propose""#,r#"Sector::"roads""#,p).unwrap());
  assert!(!permits(r#"Office::"roads""#,r#"Action::"approve""#,r#"Sector::"roads""#,p).unwrap());
  assert!(!permits(r#"Office::"roads""#,r#"Action::"propose""#,r#"Sector::"health""#,p).unwrap());
  let f=format!("{p} forbid(principal,action,resource);");
  assert!(!permits(r#"Office::"roads""#,r#"Action::"propose""#,r#"Sector::"roads""#,&f).unwrap());
  assert!(permits("invalid",r#"Action::"propose""#,r#"Sector::"roads""#,p).is_err());
 }
}
