use std::env;

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 3 || args[1] == "--version" {
        println!("nbrain-iq-qa-kw-tax 1.0.0 (Rust Native x64 - NBrain nbra.in)");
        return;
    }
    let country = args[1].to_uppercase();
    let minor: i128 = args[2].parse().unwrap_or(0);
    if country == "QA" {
        let wht = (minor * 5 + 50) / 100;
        println!("{{\"country\":\"QA\",\"gross_minor\":{},\"wht_5pct_minor\":{},\"net_minor\":{}}}", minor, wht, minor - wht);
    } else if country == "KW" {
        let dmtt = (minor * 15 + 50) / 100;
        println!("{{\"country\":\"KW\",\"fils\":{},\"dmtt_15pct_fils\":{}}}", minor, dmtt);
    } else {
        let wht = (minor * 33 + 500) / 1000;
        let stamp = (minor * 2 + 500) / 1000;
        println!("{{\"country\":\"IQ\",\"iqd\":{},\"wht_3_3pct\":{},\"stamp_0_2pct\":{},\"net\":{}}}", minor, wht, stamp, minor - wht - stamp);
    }
}
