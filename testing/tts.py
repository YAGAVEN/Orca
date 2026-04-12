import argparse
from pathlib import Path

import pyttsx3


def text_to_speech(input_file: Path, output_file: Path, rate: int | None = None) -> None:
	if not input_file.exists():
		raise FileNotFoundError(f"Input text file not found: {input_file}")

	text = input_file.read_text(encoding="utf-8").strip()
	if not text:
		raise ValueError("Input text file is empty.")

	engine = pyttsx3.init()
	if rate is not None:
		engine.setProperty("rate", rate)

	output_file.parent.mkdir(parents=True, exist_ok=True)
	engine.save_to_file(text, str(output_file))
	engine.runAndWait()


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(
		description="Convert text from a file to speech audio using pyttsx3."
	)
	parser.add_argument(
		"input_file",
		type=Path,
		help="Path to input text file.",
	)
	parser.add_argument(
		"-o",
		"--output",
		dest="output_file",
		type=Path,
		default=None,
		help="Path to output audio file (default: same name as input with .wav).",
	)
	parser.add_argument(
		"--rate",
		type=int,
		default=None,
		help="Speech rate (words per minute).",
	)
	return parser.parse_args()


def main() -> None:
	args = parse_args()
	input_path: Path = args.input_file
	output_path: Path = args.output_file or input_path.with_suffix(".wav")

	text_to_speech(input_path, output_path, args.rate)
	print(f"Audio file generated: {output_path}")


if __name__ == "__main__":
	main()
