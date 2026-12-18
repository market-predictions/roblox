--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Score = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Score"))
local function setup(player: Player)
    local stats = Instance.new("Folder")
    stats.Name = "leaderstats"
    local score = Instance.new("IntValue")
    score.Name = "Score"
    score.Value = Score.add(0, 1)
    score.Parent = stats
    stats.Parent = player
end
Players.PlayerAdded:Connect(setup)
for _, player in Players:GetPlayers() do
    setup(player)
end
