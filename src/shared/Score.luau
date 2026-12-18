--!strict
local Score = {}
function Score.add(current: number, points: number): number
    assert(current >= 0 and current % 1 == 0, "invalid score")
    assert(points >= 0 and points % 1 == 0, "invalid points")
    return current + points
end
return Score
