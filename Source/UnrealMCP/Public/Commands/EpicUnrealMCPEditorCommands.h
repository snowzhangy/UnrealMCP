#pragma once

#include "CoreMinimal.h"
#include "Json.h"

// Forward declaration for log capture
class FMCPLogCapture;

/**
 * Handler class for Editor-related MCP commands
 * Handles viewport control, actor manipulation, level management,
 * Python execution, log reading, and console commands
 */
class UNREALMCP_API FEpicUnrealMCPEditorCommands
{
public:
    FEpicUnrealMCPEditorCommands();
    ~FEpicUnrealMCPEditorCommands();

    // Handle editor commands
    TSharedPtr<FJsonObject> HandleCommand(const FString& CommandType, const TSharedPtr<FJsonObject>& Params);

private:
    // Actor manipulation commands
    TSharedPtr<FJsonObject> HandleGetActorsInLevel(const TSharedPtr<FJsonObject>& Params);
    TSharedPtr<FJsonObject> HandleFindActorsByName(const TSharedPtr<FJsonObject>& Params);
    TSharedPtr<FJsonObject> HandleSpawnActor(const TSharedPtr<FJsonObject>& Params);
    TSharedPtr<FJsonObject> HandleDeleteActor(const TSharedPtr<FJsonObject>& Params);
    TSharedPtr<FJsonObject> HandleSetActorTransform(const TSharedPtr<FJsonObject>& Params);

    // Blueprint actor spawning
    TSharedPtr<FJsonObject> HandleSpawnBlueprintActor(const TSharedPtr<FJsonObject>& Params);

    // Python execution, log reading, and console commands
    TSharedPtr<FJsonObject> HandleExecutePythonCommand(const TSharedPtr<FJsonObject>& Params);
    TSharedPtr<FJsonObject> HandleGetOutputLog(const TSharedPtr<FJsonObject>& Params);
    TSharedPtr<FJsonObject> HandleExecuteConsoleCommand(const TSharedPtr<FJsonObject>& Params);

    // Log capture device (ring buffer for output log)
    TSharedPtr<FMCPLogCapture> LogCapture;
}; 