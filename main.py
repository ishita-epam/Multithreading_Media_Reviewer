from src.cli.cli_parser import create_parser
from src.cli.cli_commands import execute_command

def main():
    parser = create_parser()
    args = parser.parse_args()
    execute_command(args)



if __name__ == "__main__":
    main()

