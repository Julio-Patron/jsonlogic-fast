use jsonlogic_fast::{get_core_info, CompiledRule};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let version = std::env::args().nth(1).expect("expected version");
    assert_eq!(get_core_info()["version"], version);
    let rule = CompiledRule::new(r#"{">=":[{"var":"subtotal"},50]}"#)?;
    let orders = [
        r#"{"subtotal":50}"#.to_owned(),
        r#"{"subtotal":49}"#.to_owned(),
    ];
    assert_eq!(rule.evaluate(&orders[0])?, true);
    assert_eq!(rule.evaluate_batch(&orders)?, [true, false]);
    println!("Rust smoke passed {version}");
    Ok(())
}
