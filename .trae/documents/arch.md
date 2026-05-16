## 1. Architecture Design
```mermaid
graph TD
    A[React App] --> B[主页面组件]
    B --> C[像素人物组件]
    B --> D[状态管理 Zustand]
    B --> E[状态切换按钮]
    B --> F[状态描述]
```

## 2. Technology Description
- **Frontend**: React@18 + TypeScript + Tailwind CSS + Vite
- **初始化工具**: vite-init
- **状态管理**: Zustand
- **构建工具**: Vite

## 3. Route Definitions
| Route | Purpose |
|-------|---------|
| / | 主页面，展示像素风人物和状态切换 |

## 4. 数据结构
### 4.1 状态类型定义
```typescript
type AppState = {
  currentMode: 'work' | 'relax';
  toggleMode: () => void;
};
```

### 4.2 像素人物数据结构
```typescript
type PixelCharacter = {
  name: string;
  description: string;
  pixels: number[][];
  colors: string[];
};
```
