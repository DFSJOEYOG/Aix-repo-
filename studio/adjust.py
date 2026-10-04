"""Non-generative photo adjustments with explicitly selected color regions."""
from io import BytesIO
import math
import re
from PIL import Image, ImageDraw, ImageEnhance, ImageOps
from .enhance import read_photo


def number(value, low, high, name):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f'{name} must be between {low} and {high}')
    return value


def validate_adjust(body, size):
    action = body.get('action')
    result = {'action': action}
    if action == 'tone':
        for key in ('brightness', 'contrast', 'saturation'):
            result[key] = number(body.get(key, 1), 0, 2, key)
    elif action == 'crop':
        ratio = body.get('ratio')
        if ratio not in ('1:1', '4:3', '3:4', '16:9', '9:16'):
            raise ValueError('Choose a supported crop ratio')
        result['ratio'] = ratio
    elif action == 'resize':
        edge = body.get('edge')
        if type(edge) is not int or not 64 <= edge <= 3840:
            raise ValueError('Longest edge must be 64–3840 pixels')
        result['edge'] = edge
    elif action == 'color':
        color = body.get('color')
        if not isinstance(color, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', color):
            raise ValueError('Choose a valid color')
        result['color'] = color
        result['opacity'] = number(body.get('opacity', .6), 0, 1, 'Color intensity')
        strokes = body.get('strokes')
        if not isinstance(strokes, list) or not 1 <= len(strokes) <= 100:
            raise ValueError('Brush over the area to recolor first (up to 100 strokes)')
        points_count = 0
        for stroke in strokes:
            if not isinstance(stroke, dict):
                raise ValueError('Invalid brush stroke')
            number(stroke.get('size'), .001, .3, 'Brush size')
            points = stroke.get('points')
            if not isinstance(points, list) or not points:
                raise ValueError('Empty brush stroke')
            points_count += len(points)
            if points_count > 10000:
                raise ValueError('Selection is too complex; clear it and try fewer strokes')
            for point in points:
                if not isinstance(point, list) or len(point) != 2:
                    raise ValueError('Invalid brush point')
                for value in point:
                    number(value, 0, 1, 'Brush coordinate')
        result['strokes'] = strokes
    else:
        raise ValueError('Unknown adjustment')
    return result


def selection(size, strokes):
    mask = Image.new('L', size)
    draw = ImageDraw.Draw(mask)
    w, h = size
    for stroke in strokes:
        diameter = max(1, round(stroke['size'] * min(size)))
        r = diameter / 2
        points = [(round(x * (w-1)), round(y * (h-1))) for x,y in stroke['points']]
        if len(points) > 1:
            draw.line(points, fill=255, width=diameter, joint='curve')
        for x,y in points:
            draw.ellipse((x-r,y-r,x+r,y+r),fill=255)
    return mask


def adjust(raw, params):
    image = read_photo(raw)
    action = params['action']
    alpha = image.getchannel('A') if image.mode == 'RGBA' else None
    if action == 'tone':
        image = image.convert('RGB')
        for cls,key in ((ImageEnhance.Brightness,'brightness'),(ImageEnhance.Contrast,'contrast'),(ImageEnhance.Color,'saturation')):
            image = cls(image).enhance(params[key])
        if alpha is not None:
            image.putalpha(alpha)
    elif action == 'crop':
        a,b = map(int,params['ratio'].split(':'))
        w,h = image.size
        if w/h > a/b:
            width = max(1,round(h*a/b)); left = (w-width)//2
            image = image.crop((left,0,left+width,h))
        else:
            height = max(1,round(w*b/a)); top = (h-height)//2
            image = image.crop((0,top,w,top+height))
    elif action == 'resize':
        scale = params['edge']/max(image.size)
        image = image.resize(tuple(max(1,round(n*scale)) for n in image.size),Image.Resampling.LANCZOS)
    elif action == 'color':
        rgb = image.convert('RGB')
        # Tint preserves shading; selection is manual, not automatic hair detection.
        gray = ImageOps.grayscale(rgb)
        tint = ImageOps.colorize(gray, black='#000000', white='#ffffff', mid=params['color'], midpoint=128)
        mask = selection(image.size,params['strokes']).point(lambda v: round(v*params['opacity']))
        image = Image.composite(tint,rgb,mask)
        if alpha is not None:
            image.putalpha(alpha)
    image.info.clear()
    out = BytesIO(); image.save(out,format='PNG')
    return out.getvalue()
