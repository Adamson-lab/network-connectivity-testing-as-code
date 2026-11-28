use std::env;
use std::net::{SocketAddr, TcpStream, ToSocketAddrs};
use std::time::{Duration, Instant};

fn main() {
    let args: Vec<String> = env::args().collect();
    let target = args.get(1).map(|s| s.as_str()).unwrap_or("127.0.0.1:443");
    let timeout = Duration::from_millis(150);

    let start = Instant::now();
    let resolved: Result<Vec<SocketAddr>, _> = target.to_socket_addrs().map(|it| it.collect());
    match resolved {
        Ok(addrs) if !addrs.is_empty() => {
            let conn = TcpStream::connect_timeout(&addrs[0], timeout);
            let elapsed_ms = start.elapsed().as_secs_f64() * 1000.0;
            match conn {
                Ok(_) => println!(
                    "rust_socket_checker target={} addr={} reachable=true elapsed_ms={:.3}",
                    target, addrs[0], elapsed_ms
                ),
                Err(e) => println!(
                    "rust_socket_checker target={} addr={} reachable=false elapsed_ms={:.3} reason="{}"",
                    target, addrs[0], elapsed_ms, e
                ),
            }
        }
        Ok(_) => println!("rust_socket_checker target={} reachable=false reason="no_addrs"", target),
        Err(e) => println!("rust_socket_checker target={} reachable=false reason="{}"", target, e),
    }
}
