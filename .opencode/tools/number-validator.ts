import { tool } from "@opencode-ai/plugin"
import path from "path"

export default tool({
  description: "Classify a number as positive, negative, or zero",

  args: {
    number: tool.schema.number().describe("Number to classify"),
  },

  async execute(args, context) {
    const script = path.join(
      context.worktree,
      "number_validator.py"
    )

    const python = path.join(
      context.worktree,
      ".venv",
      "bin",
      "python"
    )

    const result =
      await Bun.$`${python} ${script} ${args.number}`.text()

    return result.trim()
  },
})
