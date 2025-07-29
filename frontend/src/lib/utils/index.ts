export function toCamel<T>(obj: any): T {
  if (Array.isArray(obj)) {
    return obj.map(v => toCamel(v)) as any;
  } else if (obj !== null && obj.constructor === Object) {
    return Object.keys(obj).reduce((result: any, key) => {
      const camelKey = key.replace(/_([a-z])/g, g => g[1].toUpperCase());
      result[camelKey] = toCamel(obj[key]);
      return result;
    }, {});
  }
  return obj;
}
