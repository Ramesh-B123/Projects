import pandas as pd

# Normalize column names (handles ExecutionID / ExecutionId / executionID)
def normalize_columns(df):
    df.columns = df.columns.str.strip().str.lower()

    # Normalize executionid
    if "executionid" not in df.columns:
        for col in df.columns:
            if col.lower() in ["executionid", "execution_id", "executionId".lower()]:
                df.rename(columns={col: "executionid"}, inplace=True)

    return df


# ----------------------------------------------------------
#   HANDLE VIEW EXECUTION DATA
# ----------------------------------------------------------
def handle_view_execution(data, all_exec):
    df = pd.DataFrame(data)
    df = normalize_columns(df)

    if all_exec is None:
        all_exec = df
    else:
        all_exec = pd.concat([all_exec, df], ignore_index=True)

    faulted = df[df["state"].str.lower() == "faulted"]

    return df, all_exec, faulted


# ----------------------------------------------------------
#   HANDLE VIEW LOG EXECUTION DATA
# ----------------------------------------------------------
def handle_view_log(data, all_logs):
    df = pd.DataFrame(data)
    df = normalize_columns(df)

    if all_logs is None:
        all_logs = df
    else:
        all_logs = pd.concat([all_logs, df], ignore_index=True)

    return df, all_logs


# ----------------------------------------------------------
#   MERGE EXECUTION + LOGS (ONLY matching executionid)
# ----------------------------------------------------------
def merge_execution_logs(exec_df, log_df):
    if exec_df.empty or log_df.empty:
        return pd.DataFrame()

    exec_df = exec_df.copy()
    log_df = log_df.copy()

    exec_df = normalize_columns(exec_df)
    log_df = normalize_columns(log_df)

    return exec_df.merge(
        log_df,
        on="executionid",
        how="left",
        suffixes=("_exec", "_log")
    )
