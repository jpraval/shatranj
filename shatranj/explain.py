"""Plain words for how a game ended."""
def explain(game,winner,reason):
    """Two short lines saying what happened and why it counts in this variant."""
    loser="Black" if winner==1 else "White"; winner_name="White" if winner==1 else "Black"
    indian=game.key!="shatranj"; king="Raja" if indian else "Shah"
    if reason=="checkmate": return (f"The {loser} {king} is attacked","and there is no way to escape.")
    if reason=="stalemate":
        if indian: return (f"{winner_name} has no legal move but is not in check.","In this Chaturanga, the stalemated player wins.")
        return (f"{loser} has no legal move but is not in check.","In Shatranj, the player who causes this wins.")
    if reason=="bare king":
        return (f"The {loser} {king} stands alone, its army lost.",
                "In Indian play, whoever bares first wins." if indian else "It could not bare the other king in reply.")
    if reason=="both kings bare": return ("Only the two kings are left,","so neither side can win.")
    if reason=="time": return (f"{loser} ran out of time.","Clocks are a modern addition.")
    if reason.startswith("repetition"): return ("The same position came up three times.","This draw is a modern safeguard.")
    return ("50 moves each with no capture or pawn move.","This draw is a modern safeguard.")
