def report_lines(report):
    lines = [f'{report.place} · сид {report.seed} · {report.tactic} · {report.enemy}']
    for step in report.rounds:
        text = (f'{step.turn}. {step.action} | герой: {step.hero_hp} | '
                f'враг: {step.enemy_hp}')
        if step.notes:
            text += ' | ' + ', '.join(step.notes)
        lines.append(text)
    return lines + report.result
