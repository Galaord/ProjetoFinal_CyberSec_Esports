{ pkgs ? import <nixpkgs> { } }:

pkgs.mkShell {
  name = "rustrolis";

  buildInputs = with pkgs; [
    rustc
    cargo
    rust-analyzer
    rustfmt
    clippy
    pkg-config
    openssl
    gcc
  ];

  RUST_SRC_PATH = "${pkgs.rustPlatform.rustLibSrc}";

  OPENSSL_DIR = "${pkgs.openssl.dev}";
  OPENSSL_LIB_DIR = "${pkgs.openssl.out}/lib";
  OPENSSL_INCLUDE_DIR = "${pkgs.openssl.dev}/include";
  PKG_CONFIG_PATH = "${pkgs.openssl.dev}/lib/pkgconfig";

  shellHook = ''
    echo "rustrolis dev shell — cargo build / cargo clippy"
  '';
}