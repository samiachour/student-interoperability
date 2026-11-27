from grpc_tools import protoc


if __name__ == "__main__":
    exit_code = protoc.main([
        "grpc_tools.protoc",
        "-Iapp/grpc/proto",
        "--python_out=app/grpc",
        "--grpc_python_out=app/grpc",
        "app/grpc/proto/university.proto",
    ])
    raise SystemExit(exit_code)
