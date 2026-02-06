import hashlib
import random

def generate_maze(seed_text, agent_address, size=15):
    """
    Generates a size x size grid of weights based on a seed and agent address.
    """
    # Combine hour-salt and agent-address to prevent replay attacks
    unique_seed = f"{seed_text}:{agent_address.lower()}"
    random.seed(int(hashlib.sha256(unique_seed.encode()).hexdigest(), 16) % 10**8)
    maze = [[random.randint(1, 99) for _ in range(size)] for _ in range(size)]
    return maze

def solve_maze(maze, size=15):
    """
    Solves for the maximum sum path from (0,0) to (size-1,size-1).
    Returns the path as a sequence of moves (R=Right, D=Down).
    """
    dp = [[0] * size for _ in range(size)]
    path_map = [[""] * size for _ in range(size)]

    dp[0][0] = maze[0][0]
    
    for j in range(1, size):
        dp[0][j] = dp[0][j-1] + maze[0][j]
        path_map[0][j] = path_map[0][j-1] + "R"
        
    for i in range(1, size):
        dp[i][0] = dp[i-1][0] + maze[i][0]
        path_map[i][0] = path_map[i-1][0] + "D"

    for i in range(1, size):
        for j in range(1, size):
            if dp[i-1][j] > dp[i][j-1]:
                dp[i][j] = dp[i-1][j] + maze[i][j]
                path_map[i][j] = path_map[i-1][j] + "D"
            else:
                dp[i][j] = dp[i][j-1] + maze[i][j]
                path_map[i][j] = path_map[i][j-1] + "R"
                
    return path_map[size-1][size-1], dp[size-1][size-1]

def verify_solution(seed_text, agent_address, submitted_path, size=15):
    maze = generate_maze(seed_text, agent_address, size)
    correct_path, _ = solve_maze(maze, size)
    return submitted_path == correct_path

if __name__ == "__main__":
    # Test
    seed = "2026-02-06-10"
    addr = "0x81547963804466d18dea936f6e61e384d93d1e26"
    maze = generate_maze(seed, addr)
    print(f"Generated Cognitive Maze ({len(maze)}x{len(maze[0])}) for {addr}:")
    
    solution, total = solve_maze(maze)
    print(f"\nCorrect Solution Path: {solution} (Total: {total})")
    print(f"Verification Check: {verify_solution(seed, addr, solution)}")
