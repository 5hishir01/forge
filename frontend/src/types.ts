export type ForgeMode = "generate" | "repair";

export type EvalResult = {
  success: boolean;
  improvement_score: number;
  remaining_issues?: string[];
  notes?: string;
};

export type LogItem = {
  iteration: number;
  action: {
    instruction: string;
    priority?: number;
    expected_outcome?: string;
  };
  eval_result: EvalResult;
  before_image_b64?: string;
  after_image_b64?: string;
};

export type ForgeResponse = {
  status: string;
  iterations: number;
  refined_prompt: string;
  log: LogItem[];
  base_image_b64: string;
  final_image_b64: string;
};

export type RepairResponse = {
  status: string;
  iterations: number;
  log: LogItem[];
  original_image_b64: string;
  final_image_b64: string;
};
