"""Audit measured figure spacing in mm; never render or modify artwork."""
import argparse
import json
import math
from pathlib import Path


def finite(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError('Coordinates, targets and tolerances must be finite numbers')
    return value


def audit(data):
    if data.get('units') != 'mm':
        raise ValueError('Expected units="mm" and top-left-origin rectangles')
    width, height = map(finite, data['canvas_mm'])
    if width <= 0 or height <= 0:
        raise ValueError('Canvas dimensions must be positive')
    nodes = data['nodes']
    for key, rect in nodes.items():
        if len(rect) != 4:
            raise ValueError(f'{key}: expected [left,top,right,bottom]')
        l, t, r, b = map(finite, rect)
        if l > r or t > b:
            raise ValueError(f'{key}: reversed rectangle')
    if not data['checks']:
        raise ValueError('At least one measured check is required')
    rows, ids = [], set()
    for c in data['checks']:
        if c['id'] in ids:
            raise ValueError('Duplicate check id: '+c['id'])
        ids.add(c['id'])
        if not isinstance(c.get('reference'), str) or not c['reference'].strip():
            raise ValueError(c['id']+': reference/parameter provenance is required')
        target, tol = finite(c['target_mm']), finite(c['tolerance_mm'])
        if target < 0 or tol < 0:
            raise ValueError('Targets and tolerances must be nonnegative')
        a, kind = nodes[c['a']], c['kind']
        if kind == 'left_margin': actual, axis, derivative = a[0], 'x', 1
        elif kind == 'right_margin': actual, axis, derivative = width-a[2], 'x', -1
        elif kind == 'top_margin': actual, axis, derivative = a[1], 'y', 1
        elif kind == 'bottom_margin': actual, axis, derivative = height-a[3], 'y', -1
        elif kind == 'horizontal_gap': actual, axis, derivative = nodes[c['b']][0]-a[2], 'x', 1
        elif kind == 'vertical_gap': actual, axis, derivative = nodes[c['b']][1]-a[3], 'y', 1
        else: raise ValueError('Unknown check kind: '+kind)
        row = dict(c, actual_mm=actual, error_mm=actual-target,
                   status='PASS' if actual >= -1e-9 and abs(actual-target) <= tol+1e-9 else 'FAIL')
        move = c.get('move')
        allowed_moves = ('a', 'b') if kind.endswith('_gap') else ('a',)
        if move is not None and move not in allowed_moves:
            raise ValueError(c['id']+': invalid movable node')
        if row['status'] == 'FAIL' and move:
            if kind.endswith('_gap') and move == 'a': derivative = -1
            delta = (target-actual)/derivative
            row['suggestion'] = {'node':c[move], 'axis':axis, 'delta_mm':delta,
                                 'scope':'Single constraint only; apply in native editor and remeasure all linked constraints'}
        rows.append(row)
    return {'units':'mm', 'canvas_mm':[width,height], 'status':'PASS' if all(r['status']=='PASS' for r in rows) else 'FAIL',
            'checks':rows, 'failed_checks':sum(r['status']=='FAIL' for r in rows),
            'artwork_modified':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    try:
        result=audit(json.loads(args.input.read_text(encoding='utf-8-sig')))
        args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    except (OSError,ValueError,KeyError,TypeError) as exc:
        parser.exit(2,f'Invalid spacing input: {exc}\n')
    print(f"{result['status']}: {len(result['checks'])} checks, {result['failed_checks']} outside tolerance")
    return 0 if result['status']=='PASS' else 1


if __name__=='__main__':
    raise SystemExit(main())
